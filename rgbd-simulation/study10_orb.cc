#include "System.h"
#include <unistd.h>
#include <cstdio>
int main(int argc,char **argv){
    if(argc!=4)return 2;
    int channel=atoi(argv[3]);
    ORB_SLAM3::System slam(argv[1],argv[2],ORB_SLAM3::System::RGBD,false);
    auto atlas=slam.mpAtlas;
    ORB_SLAM3::Map *prior=nullptr;
    for(auto m:atlas->GetAllMaps()){
        if(m->KeyFramesInMap()>0 && (!prior || m->KeyFramesInMap()>prior->KeyFramesInMap()))prior=m;
    }
    if(!prior)return 5;
    atlas->ChangeMap(prior);
    slam.ActivateLocalizationMode();
    auto tr=slam.mpTracker;
    tr->mState=ORB_SLAM3::Tracking::LOST;
    auto frames=prior->GetAllKeyFrames();
    tr->mpReferenceKF=frames.front();
    tr->mpLastKeyFrame=frames.front();
    fprintf(stderr,"PRIOR %lu %zu %d\n",prior->GetId(),frames.size(),prior->MapPointsInMap());
    cv::Mat rgb(480,640,CV_8UC3),depth(480,640,CV_32FC1);
    dprintf(channel,"READY\n");
    double t;
    while(fread(&t,sizeof(double),1,stdin)==1){
        if(fread(rgb.data,1,rgb.total()*3,stdin)!=rgb.total()*3)return 3;
        if(fread(depth.data,4,depth.total(),stdin)!=depth.total())return 4;
        auto T=slam.TrackRGBD(rgb,depth,t).inverse();
        fprintf(stderr,"TRACK %.6f %d %lu %d %d\n",t,slam.GetTrackingState(),atlas->GetCurrentMap()->GetId(),tr->mnMatchesInliers,tr->mbVO);
        if(atlas->GetCurrentMap()!=prior)return 6;
        auto p=T.translation();
        auto R=T.rotationMatrix();
        dprintf(channel,"%d %.9f %.9f %.9f %.9f\n",slam.GetTrackingState(),
                p[2],-p[0],atan2(-R(0,2),R(2,2)),-p[1]);
    }
    slam.Shutdown();
    return 0;
}
