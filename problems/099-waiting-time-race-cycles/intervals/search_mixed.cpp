// Numerical heuristic (not a certificate). g++ -O3 -std=c++17 search_profiles.cpp -o profiles
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <vector>
#include <string>
using namespace std;
struct W{string w;vector<pair<int,int>> borders;double mean;vector<double> coeff;double c;};
vector<W> words(int m,double p){
 map<vector<pair<int,int>>,string> uniq;
 for(int l=1;l<=m;l++)for(int bits=0;bits<(1<<l);bits++){
   string w(l,'H');for(int k=0;k<l;k++)if(bits>>k&1)w[k]='T';
   vector<pair<int,int>> key;for(int b=1;b<=l;b++)if(w.substr(0,b)==w.substr(l-b))key.push_back({b,count(w.begin(),w.begin()+b,'H')});
   uniq.try_emplace(key,w);
 }
 vector<W> out; double q=1-p;
 for(auto &[key,w]:uniq){
  double mean=0, c=0;int m=w.size();
  for(auto [b,h]:key){double prob=pow(p,h)*pow(q,b-h);mean+=1/prob;if(b==m)c=prob;}
  // Extreme means not needed for this exploration; heuristic cutoff.
  if(mean>1e8)continue;
  vector<double> d(m+1,0);d[m]=c;
  for(auto [b,h]:key){double co=c/(pow(p,h)*pow(q,b-h));d[m-b]+=co;d[m-b+1]-=co;}
  out.push_back({w,key,mean,d,c});
 }
 sort(out.begin(),out.end(),[](W&a,W&b){return a.mean<b.mean;});return out;
}
struct Mat{
 int n;vector<vector<double>> power;
 Mat(string w,double p,int maxm):n(w.size()){
  vector<array<int,2>> next(n);
  for(int i=0;i<n;i++)for(int j=0;j<2;j++){
   string s=w.substr(0,i)+(j?'T':'H');int k=s.size();
   while(s.substr(s.size()-k)!=w.substr(0,k))--k;next[i][j]=k;
  }
  power.resize(maxm+1,vector<double>(n*n));for(int i=0;i<n;i++)power[0][i*n+i]=1;
  for(int m=1;m<=maxm;m++)for(int i=0;i<n;i++)for(int j=0;j<n;j++){
   double z=power[m-1][i*n+j];
   if(next[j][0]<n)power[m][i*n+next[j][0]]+=z*p;
   if(next[j][1]<n)power[m][i*n+next[j][1]]+=z*(1-p);
  }
 }
 double win(const W&u){
  int m=u.w.size();double A[100][101]={};
  for(int i=0;i<n;i++)for(int j=0;j<n;j++){
    for(int k=0;k<=m;k++)A[i][j]+=u.coeff[k]*power[k][i*n+j];
    A[i][n]+=u.c*(power[m-1][i*n+j]+power[m][i*n+j]);
  }
  for(int j=0;j<n;j++){
   int s=j;for(int i=j+1;i<n;i++)if(abs(A[i][j])>abs(A[s][j]))s=i;
   if(abs(A[s][j])<1e-15)return NAN;
   for(int k=j;k<=n;k++)swap(A[s][k],A[j][k]);
   for(int i=j+1;i<n;i++){double f=A[i][j]/A[j][j];for(int k=j+1;k<=n;k++)A[i][k]-=f*A[j][k];}
  }
  double x[100]={};for(int i=n-1;i>=0;i--){double z=A[i][n];for(int j=i+1;j<n;j++)z-=A[i][j]*x[j];x[i]=z/A[i][i];}
  return x[0]/2;
 }
};

W make(string w,double p){
 int m=w.size();double q=1-p;vector<pair<int,int>> b;double mean=0,c=0;
 for(int k=1;k<=m;k++)if(w.substr(0,k)==w.substr(m-k)){
  int h=count(w.begin(),w.begin()+k,'H');b.push_back({k,h});double prob=pow(p,h)*pow(q,k-h);mean+=1/prob;if(k==m)c=prob;
 }
 vector<double> d(m+1);d[m]=c;
 for(auto [k,h]:b){double x=c/(pow(p,h)*pow(q,k-h));d[m-k]+=x;d[m-k+1]-=x;}
 return {w,b,mean,d,c};
}
int main(int argc,char**argv){
 cout<<setprecision(12);
 const int maxm=75;
 for(int i=1;i<argc;i++){
  double p=stod(argv[i]); auto cs=words(7,p);
  vector<W> runs;vector<Mat> mats; for(int n=1;n<=maxm;n++){runs.push_back(make(string(n,'H'),p));mats.emplace_back(runs.back().w,p,maxm);}
  double best=0;string av,bv,cv;
  for(auto &c:cs){
   if(count(c.w.begin(),c.w.end(),'T')<2 || c.mean>5000)continue;
   Mat mc(c.w,p,maxm);
   // Smallest run C beats; increasing the run length only hurts its score against B.
   int lo=0,hi=maxm-1;
   if(mc.win(runs[hi])>=.5)continue;
   while(lo<hi){int mid=(lo+hi)/2;if(mc.win(runs[mid])<.5)hi=mid;else lo=mid+1;}
   for(int n=lo;n<=min(lo+1,maxm-1);n++){
    double ca=.5-mc.win(runs[n]);if(ca<=best)continue;
    for(int k=0;k<maxm/2;k++){
     auto bmake=[&](int h){return make(string(k,'H')+"T"+string(h-k,'H'),p);};
     int l=max(1,2*k),r=maxm-1;if(mc.win(bmake(l))<=.5)continue;
     while(l<r){int mid=(l+r+1)/2;if(mc.win(bmake(mid))>.5)l=mid;else r=mid-1;}
     // Largest B beating C is best against the run; try one shorter too.
     for(int h=l;h>=max(2*k,l-1);h--){
      auto b=bmake(h);double bc=mc.win(b)-.5;if(bc<=best)continue;
      double ab=.5-mats[n].win(b);
      double v=min({ab,bc,ca});
      if(v>best){best=v;av=runs[n].w;bv=b.w;cv=c.w;}
     }
    }
   }
  }
  cout<<p<<",0,"<<best;if(best>0)cout<<","<<av<<","<<bv<<","<<cv;cout<<endl;
 }
}
