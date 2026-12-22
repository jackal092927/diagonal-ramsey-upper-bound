#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <thread>
#include <vector>
using namespace std;
using L=long long;
struct offer{L l,r; double a,b,c,d;int k;};
constexpr L S=1000000000000;
struct interval{L l,r;int k;bool operator<(const interval&o) const{return l<o.l;}};
bool solve(vector<offer>&vec,double T, L *ans=nullptr) {
 vector<interval> ranges;
 for(auto p:vec){
  double l=p.l,r=p.r,g=r-l;
  if(min(p.a,p.b)>T || min(p.c,p.d)>T) continue;
  if(p.a>T)l=max(l,p.l+g*(p.a-T)/(p.a-p.b));
  if(p.c>T)l=max(l,p.l+g*(p.c-T)/(p.c-p.d));
  if(p.b>T)r=min(r,p.l+g*(T-p.a)/(p.b-p.a));
  if(p.d>T)r=min(r,p.l+g*(T-p.c)/(p.d-p.c));
  if(ceil(l)<floor(r)){
   interval q{(L)ceil(l),(L)floor(r),p.k};
   if(!ranges.empty()&&ranges.back().l<=q.l&&ranges.back().r>=q.r)continue;
   ranges.push_back(q);
  }
 }
 sort(ranges.begin(),ranges.end());
 L cur=0;
 int ptr=0,cnt=0;
 while(cur<S){
  L best=cur;int idx=-1;
  while(ptr<(int)ranges.size()&&ranges[ptr].l<=cur){
    auto q=ranges[ptr++];if(q.r>best){best=q.r;idx=q.k;}
  }
  if(idx<0)return false;
  cur=best;
  if(ans){if(cnt>=512)abort();ans[2*cnt]=idx;ans[2*cnt+1]=best;cnt++;}
 }
 return true;
}
extern "C" void step (int n, int s, int end, double *data, double *f, double*out,L *choice,int save,int solo,double* coords){
 auto work=[&](int id){for(int j=s+id;j<end;j+=4){
   double a=f[j],b=solo?a:f[j+1];
   double t=coords[j],t1=coords[j+(!solo)];
   double lo=-0.001,hi=0.00001;
   vector<offer> all;
   double cap=0.000012;
   for(int loop=0;;loop++){
    for(int i=0;i<n;i++){
     auto p=data+6*i;
     double u=p[2]+t*p[3]-a,v=p[4]+t*p[5]-a;
     if(min(u,v)>cap)continue;
     double x=p[2]+t1*p[3]-b,y=p[4]+t1*p[5]-b;
     if(min(x,y)>cap)continue;
     all.push_back({(L)p[0],(L)p[1],u,v,x,y,i});
    }
    if(solve(all,hi))break;
    if(solve(all,cap)){hi=cap;break;}
    if(loop>5)abort();
    all.clear();lo=cap;cap*=8;
   }
   if(lo<0&&solve(all,lo))lo=-1;
   for(int it=0;it<32;it++){
    double m=(lo+hi)/2;
    if(solve(all,m))hi=m;else lo=m;
   }
   out[j]=hi;
   if(save&&!solve(all,hi+1e-12,choice+(j-s)*1024))abort();
 }};
 thread b(work,1),c(work,2),d(work,3);work(0);b.join();c.join();d.join();
}
extern "C" void early(double*a,double*c,double*L,int n,int start,int stop,int m,double*P,int*U){
    for(int j=start;j<stop;++j){
        double best=100, b0=0; int id=0;
        for(int k=0;k<m;++k){
            double y=(c[k]-a[k])/n;
            double g=max(a[k]+y*j+3e-12,P[j]);
            if(j==start&&g>P[j])continue;
            double h=max(a[k]+y*(j+1)+3e-12, (L[k]+(n-j-1)*g)/(n-j)+5e-15);
            if(h<best){id=k;b0=g;best=h;}
        }
        U[j-start]=id;
        P[j]=b0;P[j+1]=max(P[j+1],best);
    }
}
