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
  int m=u.w.size();double A[20][21]={};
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
  double x[20]={};for(int i=n-1;i>=0;i--){double z=A[i][n];for(int j=i+1;j<n;j++)z-=A[i][j]*x[j];x[i]=z/A[i][i];}
  return x[0]/2;
 }
};
int main(int argc,char**argv){
 int m=stoi(argv[1]);cout<<setprecision(12);
 for(int z=2;z<argc;z++){
  double p=stod(argv[z]);auto w=words(m,p);int n=w.size();vector<Mat> mats;for(auto &v:w)mats.emplace_back(v.w,p,m);
  vector<vector<pair<int,double>>> go(n);vector<vector<double>> score(n,vector<double>(n));
  for(int i=0;i<n;i++)for(int j=i+1;j<n && w[j].mean<=1.5*w[i].mean;j++){
    double x=mats[j].win(w[i])-.5;if(!isfinite(x))continue;
    score[i][j]=x;score[j][i]=-x;if(x>0)go[i].push_back({j,x});if(x<0)go[j].push_back({i,-x});
  }
  double best=0;int a=-1,b=-1,c=-1;
  for(int i=0;i<n;i++)for(auto [j,x]:go[i])for(auto [k,y]:go[j]){
   double r=min({x,y,score[k][i]});if(r>best){best=r;a=i;b=j;c=k;}
  }
  cout<<p<<","<<n<<","<<best;if(a>=0)cout<<","<<w[a].w<<","<<w[b].w<<","<<w[c].w;cout<<endl;
 }
}
