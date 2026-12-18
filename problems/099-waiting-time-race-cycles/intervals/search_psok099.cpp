// Heuristic only. Compile: g++ -O3 -std=c++17 search_psok099.cpp -o search
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <map>
#include <vector>
#include <tuple>
#include <set>
using namespace std;
struct Word { int h,k; // k=-1: H^h; otherwise H^k T H^(h-k)
 bool operator<(const Word &o) const {return tie(h,k)<tie(o.h,o.k);}
};
struct Law {vector<double> f,s;};
struct Result {double margin=-1; Word A{},B{},C{}; double ab=0,bc=0,ca=0;};
struct Search {
 double p,q; int L;
 map<Word,Law> cache;
 Search(double p):p(p),q(1-p),L(max(1500,(int)ceil(25/q))){}
 const Law& law(Word w){
  auto it=cache.find(w); if(it!=cache.end())return it->second;
  Law z; z.f.assign(L+1,0);z.s.assign(L+1,1);
  int h=w.h,k=w.k,m=h+(k>=0); double c=pow(p,h),e=0;
  if(k<0){for(int t=m;t<=L;++t){z.f[t]= t==m?c:q*c*z.s[t-1-m];z.s[t]=z.s[t-1]-z.f[t];}}
  else {c*=q;double v=q*pow(p,h-k);for(int t=m;t<=L;++t){
   e=p*e+v*z.f[t-m+k]-c*z.f[t-m];
   z.f[t]=c*z.s[t-m]-e;z.s[t]=z.s[t-1]-z.f[t];
  }}
  return cache.emplace(w,move(z)).first->second;
 }
 double win(Word a,Word b) {
  const Law &u=law(a),&v=law(b);
  double x=0;for(int t=1;t<=L;++t)x+=u.f[t]*(v.s[t]+.5*v.f[t]);return x;
 }
 Result run(){
  Result best;
  set<int> ns;
  int nmin=max(2,(int)(.55/q)),nmax=max(12,(int)ceil(1.65/q));
  int step=max(1,(nmax-nmin)/24);
#ifdef FINE
  nmin=max(2,(int)(.40/q)); nmax=(int)ceil(2.4/q); step=1;
#endif
  for(int n=nmin;n<=nmax;n+=step)ns.insert(n);
  ns.insert(max(1,(int)round(1.2221/(-log(p)))));
  for(int n:ns){
   Word a{n,-1}; vector<pair<Word,double>> below,above;
   // all k at moderate q, sampled k otherwise; monotonic h for fixed k
   int kmax=max(3,(int)ceil(.63/q)),ks=max(1,kmax/24);
#ifdef FINE
   kmax=(int)ceil(.90/q);ks=1;
#endif
   set<int> kvals;for(int k=0;k<=kmax;k+=ks)kvals.insert(k);
   kvals.insert(max(0,(int)round(.04/q)));kvals.insert(max(0,(int)round(.36/q)));
   for(int k:kvals){
    int l=max(1,2*k),r=max(l+1,(int)ceil(2.3/q));
    if(win(a,{r,k})<.5)continue;
    while(l<r){int m=(l+r)/2;if(win(a,{m,k})>.5)r=m;else l=m+1;}
    // nearest on both sides; larger steps when q is small
    int jump=max(1,(int)round(.003/q));
    for(int offset:{-1,-1-jump,-1-2*jump,0,jump,2*jump}){
     int h=l+offset;if(h<max(1,2*k))continue;Word w{h,k};double v=win(a,w);
     if(v>.5)below.push_back({w,v});else above.push_back({w,1-v});
    }
   }
   // free distribution cache periodically; limit score operations when cannot improve
   for(auto [b,ab]:below)for(auto [c,ca]:above){
    if(min(ab,ca)-.5<=best.margin)continue;
    double bc=win(b,c),m=min({ab,bc,ca})-.5;
    if(m>best.margin)best={m,a,b,c,ab,bc,ca};
   }
   if(cache.size()>200)cache.clear();
  }
  return best;
 }
};
int main(int argc,char**argv){
 cout<<setprecision(12);
 for(int i=1;i<argc;++i){
  double p=stod(argv[i]);Search s(p);auto r=s.run();
  cout<<p<<","<<r.A.h<<","<<r.B.h<<","<<r.B.k<<","<<r.C.h<<","<<r.C.k<<","<<r.ab<<","<<r.bc<<","<<r.ca<<","<<r.margin<<endl;
 }
}
