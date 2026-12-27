#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#include <opencv2/core.hpp>
#include <opencv2/dnn.hpp>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>

#include "System.h"

namespace {
using Clock = std::chrono::steady_clock;
using Seconds = std::chrono::duration<double>;

struct FramePair {
    double timestamp;
    std::string rgb;
    std::string depth;
};

std::vector<FramePair> LoadPairs(const std::string& path)
{
    std::ifstream table(path);
    if (!table)
        throw std::runtime_error("Cannot read " + path);

    std::vector<FramePair> pairs;
    std::string line;
    while (std::getline(table, line)) {
        const auto first = line.find_first_not_of(" \t\r");
        if (first == std::string::npos || line[first] == '#')
            continue;

        FramePair pair;
        double depth_stamp;
        std::istringstream row(line);
        if (!(row >> pair.timestamp >> pair.rgb >> depth_stamp >> pair.depth)
            || !std::isfinite(pair.timestamp) || !std::isfinite(depth_stamp)
            || (!pairs.empty() && pair.timestamp <= pairs.back().timestamp)) {
            throw std::runtime_error("Invalid or non-increasing association row: " + line);
        }
        pairs.push_back(pair);
    }
    if (pairs.empty())
        throw std::runtime_error("No RGB-D pairs in " + path);
    return pairs;
}

cv::Mat HumanMask(cv::dnn::Net& model, const cv::Mat& rgb)
{
    const cv::Size input_size(192, 192);
    const auto blob = cv::dnn::blobFromImage(
        rgb, 1.0 / 127.5, input_size, cv::Scalar(127.5, 127.5, 127.5), true);
    model.setInput(blob);
    cv::Mat scores = model.forward();
    if (scores.dims != 4 || scores.type() != CV_32F || !scores.isContinuous()
        || scores.size[0] != 1 || scores.size[1] != 2
        || scores.size[2] != input_size.height || scores.size[3] != input_size.width) {
        throw std::runtime_error("Unexpected PP-HumanSeg tensor");
    }

    cv::Mat background, person, mask;
    cv::resize(cv::Mat(input_size, CV_32F, scores.ptr<float>(0, 0)),
               background, rgb.size(), 0, 0, cv::INTER_LINEAR);
    cv::resize(cv::Mat(input_size, CV_32F, scores.ptr<float>(0, 1)),
               person, rgb.size(), 0, 0, cv::INTER_LINEAR);
    cv::compare(person, background, mask, cv::CMP_GT);
    return mask;
}
}  // namespace

int main(int argc, char** argv)
{
    if (argc != 5 && argc != 6) {
        std::cerr << "Usage: rgbd_online VOCAB CONFIG DATASET ASSOCIATIONS [MODEL.onnx]\n";
        return 2;
    }

    try {
        const auto pairs = LoadPairs(argv[4]);
        const std::string sequence = std::string(argv[3]) + "/";
        const bool use_model = argc == 6;
        cv::setNumThreads(2);
        cv::dnn::Net model;
        if (use_model) {
            model = cv::dnn::readNetFromONNX(argv[5]);
            model.setPreferableBackend(cv::dnn::DNN_BACKEND_OPENCV);
            model.setPreferableTarget(cv::dnn::DNN_TARGET_CPU);
        }
        std::ofstream log("frames.csv");
        log.exceptions(std::ios::badbit | std::ios::failbit);
        log << "timestamp,state,keypoints,tracking_seconds,load_seconds,inference_seconds,"
               "decoded_to_track_return_seconds,scheduled_to_track_return_seconds,"
               "mask_source_timestamp,mask_fraction\n" << std::fixed << std::setprecision(9);

        ORB_SLAM3::System slam(argv[1], argv[2], ORB_SLAM3::System::RGBD, false);
        try {
            if (slam.GetImageScale() != 1.f)
                throw std::runtime_error("Use native-resolution RGB-D calibration");

            const auto origin = Clock::now();
            const double start_stamp = pairs.front().timestamp;
            for (const auto& pair : pairs) {
                const auto scheduled = origin + std::chrono::duration_cast<Clock::duration>(
                    Seconds(pair.timestamp - start_stamp));
                std::this_thread::sleep_until(scheduled);
                const auto load_start = Clock::now();
                const cv::Mat rgb = cv::imread(sequence + pair.rgb, cv::IMREAD_COLOR);
                const cv::Mat depth = cv::imread(sequence + pair.depth, cv::IMREAD_UNCHANGED);
                const auto decoded = Clock::now();
                if (rgb.empty() || depth.type() != CV_16UC1 || depth.size() != rgb.size())
                    throw std::runtime_error("Invalid RGB-D pair at " + pair.rgb);

                const cv::Mat mask = use_model ? HumanMask(model, rgb) : cv::Mat();
                const auto tracking_start = Clock::now();
                slam.TrackRGBD(rgb, depth, pair.timestamp, {}, "", mask);
                const auto tracked = Clock::now();

                log << pair.timestamp << ',' << slam.GetTrackingState() << ','
                    << slam.GetTrackedKeyPointsUn().size() << ','
                    << Seconds(tracked - tracking_start).count() << ','
                    << Seconds(decoded - load_start).count() << ',';
                if (use_model)
                    log << Seconds(tracking_start - decoded).count();
                log << ',' << Seconds(tracked - decoded).count() << ','
                    << Seconds(tracked - scheduled).count() << ',';
                if (use_model)
                    log << pair.timestamp << ',' << cv::countNonZero(mask) / double(mask.total());
                else
                    log << ',';
                log << '\n';
            }
        } catch (...) {
            slam.Shutdown();
            throw;
        }
        slam.Shutdown();
        log.close();
        slam.SaveTrajectoryTUM("CameraTrajectory.txt");
        slam.SaveKeyFrameTrajectoryTUM("KeyFrameTrajectory.txt");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
