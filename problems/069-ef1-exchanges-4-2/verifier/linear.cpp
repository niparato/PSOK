// Exact checked-rational simplex service. Overflow delegates to Python.
#include <iostream>
#include <vector>
#include <limits>
#include <stdexcept>
#include <algorithm>
using I = long long;
using W = __int128;
I gcd(I a,I b) { if(a<0)a=-a; if(b<0)b=-b; while(b){I t=a%b;a=b;b=t;}return a; }
struct Q {
    I n,d;
    Q(I v=0):n(v),d(1){}
    Q(W a,W b) {
        if(!b)throw std::runtime_error("division");
        if(b<0){a=-a;b=-b;}
        W lim=std::numeric_limits<I>::max();
        if(a>lim || a < -lim || b>lim) throw std::overflow_error("fraction");
        n=(I)a;d=(I)b;
        I g=gcd(n,d);n/=g;d/=g;
    }
    Q operator+(Q b)const{return Q(W(n)*b.d+W(b.n)*d,W(d)*b.d);}
    Q operator-(Q b)const{return Q(W(n)*b.d-W(b.n)*d,W(d)*b.d);}
    Q operator*(Q b)const{return Q(W(n)*b.n,W(d)*b.d);}
    Q operator/(Q b)const{return Q(W(n)*b.d,W(d)*b.n);}
};
std::ostream& operator<<(std::ostream&o,Q a){return o<<a.n<<'/'<<a.d;}
void solve(const std::vector<std::vector<int>>& rows,int m){
    int r=(int)rows.size();
    std::vector<std::vector<Q>> t(r,std::vector<Q>(m+1));
    std::vector<int> basis(r),nb(m);
    for(int i=0;i<r;i++){basis[i]=m+i;for(int j=0;j<m;j++)t[i][j]=Q(-rows[i][j]);t[i][m]=Q(-1);}
    for(int j=0;j<m;j++)nb[j]=j;
    while(true){
        int leave=-1;
        for(int i=0;i<r;i++)if(t[i][m].n<0 && (leave<0 || basis[i]<basis[leave]))leave=i;
        if(leave<0){
            std::vector<Q>x(m);
            for(int i=0;i<r;i++)if(basis[i]<m)x[basis[i]]=t[i][m];
            std::cout<<"SAT";for(Q a:x)std::cout<<' '<<a;std::cout<<'\n'<<std::flush;return;
        }
        int enter=-1;
        for(int j=0;j<m;j++)if(t[leave][j].n<0 && (enter<0 || nb[j]<nb[enter]))enter=j;
        if(enter<0){
            std::vector<std::pair<int,Q>> weights;
            if(basis[leave]>=m)weights.push_back({basis[leave]-m,Q(1)});
            for(int j=0;j<m;j++)if(nb[j]>=m && t[leave][j].n>0)weights.push_back({nb[j]-m,t[leave][j]});
            std::cout<<"UNSAT "<<weights.size();for(auto w:weights)std::cout<<' '<<w.first<<' '<<w.second;std::cout<<'\n'<<std::flush;return;
        }
        Q pivot=t[leave][enter];
        std::vector<Q> row(m+1);
        for(int j=0;j<=m;j++)row[j]=t[leave][j]/pivot;
        row[enter]=Q(1)/pivot;
        for(int i=0;i<r;i++)if(i!=leave && t[i][enter].n){
            Q factor=t[i][enter];
            for(int j=0;j<=m;j++)if(j!=enter)t[i][j]=t[i][j]-factor*row[j];
            t[i][enter]=Q(0)-factor*row[enter];
        }
        t[leave]=row;
        std::swap(basis[leave],nb[enter]);
    }
}
int main(){
    std::ios::sync_with_stdio(false);std::cin.tie(nullptr);
    int r,m;
    while(std::cin>>r>>m){
        if(r<0||m<1)return 1;
        std::vector<std::vector<int>>rows(r,std::vector<int>(m));
        for(auto& row:rows)for(int& x:row)if(!(std::cin>>x))return 1;
        try{solve(rows,m);}catch(const std::overflow_error&){std::cout<<"OVERFLOW\n"<<std::flush;}
    }
}
