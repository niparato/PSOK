// Exhaustive turn-word search. See NOTES.txt for completeness/pruning proofs.
#include <algorithm>
#include <atomic>
#include <cerrno>
#include <climits>
#include <cstdlib>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

static const int ux[4]={0,1,0,-1}, uy[4]={1,0,-1,0};
struct Job { std::vector<int> word; int necklace_period; };
struct Search {
    int n, side; std::string prefix; bool necklaces;
    std::vector<int> w, board, first, gx, gy;
    std::vector<Job>* jobs=nullptr; int split=0;
    std::atomic<bool>* found=nullptr; std::string* answer=nullptr; std::mutex* lock=nullptr;
    Search(int n_,const std::string& s):n(n_),side(2*n+1),prefix(s),necklaces(s.empty()),
        w(n+1,0), board(size_t(side)*side,-1),first(size_t(side)*side,-1) {}
    int index(int x,int y) const {return (x+n)*side+y+n;}
    bool criterion(int dx,int dy,int xmin,int xmax,int ymin,int ymax) {
        if(dx==0 && dy==0) return false;
        // Each occupied lattice point is an alternating block already. Its
        // first turn must follow the last turn at the nearest higher point.
        for(int k=int(gx.size())-1;k>=0;--k) {
            int x=gx[k],y=gy[k], f=first[index(x,y)];
            x+=dx; y+=dy;
            int expected=1; // highest block in the class starts R
            while(x>=xmin && x<=xmax && y>=ymin && y<=ymax) {
                int v=board[index(x,y)];
                if(v!=-1){expected=v; break;}
                x+=dx; y+=dy;
            }
            if(f!=expected)return false;
        }
        return true;
    }
    void dfs(int t,int p,int x,int y,int q,int r,int xmin,int xmax,int ymin,int ymax) {
        if(found && found->load(std::memory_order_relaxed))return;
        int used=t-1, left=used-r, remaining=n-used;
        if(r+remaining<left)return; // total R >= total L is necessary
        if(t==n+1) {
            if(q || (necklaces && n%p) || !criterion(x,y,xmin,xmax,ymin,ymax))return;
            std::string s;for(int i=1;i<=n;i++)s+=w[i]?'R':'L';
            std::lock_guard<std::mutex> guard(*lock);
            if(!found->load()){*answer=s;found->store(true);}
            return;
        }
        if(jobs && used==split) {
            jobs->push_back({std::vector<int>(w.begin(),w.begin()+t),p});return;
        }
        int pos=index(x,y), old=board[pos];
        bool fresh=old==-1;
        if(fresh){gx.push_back(x);gy.push_back(y);}
        int lo=necklaces?w[t-p]:0;
        for(int c=lo;c<2;c++) {
            if(used<int(prefix.size()) && c!=(prefix[used]=='R'))continue;
            if(old!=-1 && c!=old)continue;
            int h=(q+(c?1:3))&3;
            if(remaining==1 && h!=0)continue;
            w[t]=c;board[pos]=1-c;
            if(fresh)first[pos]=c;
            dfs(t+1,necklaces && c!=lo?t:p,x+ux[h],y+uy[h],h,r+c,
                std::min(xmin,x),std::max(xmax,x),std::min(ymin,y),std::max(ymax,y));
        }
        board[pos]=old;
        if(fresh){first[pos]=-1;gx.pop_back();gy.pop_back();}
    }
    void execute(const Job& j) {
        int x=0,y=0,q=0,r=0,xmin=0,xmax=0,ymin=0,ymax=0;
        for(int i=1;i<int(j.word.size());i++) {
            int c=j.word[i], pos=index(x,y);w[i]=c;
            if(board[pos]==-1){gx.push_back(x);gy.push_back(y);first[pos]=c;}
            board[pos]=1-c;
            xmin=std::min(xmin,x);xmax=std::max(xmax,x);
            ymin=std::min(ymin,y);ymax=std::max(ymax,y);
            r+=c;q=(q+(c?1:3))&3;x+=ux[q];y+=uy[q];
        }
        dfs(int(j.word.size()),j.necklace_period,x,y,q,r,xmin,xmax,ymin,ymax);
        for(size_t k=0;k<gx.size();k++){int pos=index(gx[k],gy[k]);board[pos]=-1;first[pos]=-1;}
        gx.clear();gy.clear();
    }
};
int main(int argc,char**argv) {
    try {
        if(argc!=3)throw std::runtime_error("expected period and prefix");
        char* end=nullptr;errno=0;long long v=strtoll(argv[1],&end,10);
        if(errno || *end || v<1 || v>(INT_MAX-1)/2)throw std::runtime_error("period cannot be represented by search engine");
        int n=int(v);std::string prefix=argv[2];
        if(prefix.size()>size_t(n) || prefix.find_first_not_of("RL")!=std::string::npos)throw std::runtime_error("invalid prefix");
        if(n&1){std::cout<<"NONE\n";return 0;}
        // Index arithmetic uses int; detect resource/representation failures,
        // never mistake such a failure for an exhaustive negative result.
        if((2LL*n+1)*(2LL*n+1)>INT_MAX)throw std::runtime_error("board index capacity exceeded");
        std::vector<Job> jobs;
        Search generator(n,prefix);generator.jobs=&jobs;
        generator.split=std::min(n-1,std::max(14,int(prefix.size())+4));
        generator.dfs(1,1,0,0,0,0,0,0,0,0);
        std::atomic<size_t> next{0};std::atomic<bool> found{false};std::string answer;std::mutex lock;
        unsigned count=std::min<size_t>(16,jobs.size());
        std::vector<std::thread> threads;
        for(unsigned k=0;k<count;k++)threads.emplace_back([&]{
            Search s(n,prefix);s.found=&found;s.answer=&answer;s.lock=&lock;
            while(!found.load(std::memory_order_relaxed)) {
                size_t j=next.fetch_add(1);if(j>=jobs.size())break;s.execute(jobs[j]);
            }
        });
        for(auto& t:threads)t.join();
        if(found)std::cout<<"FOUND "<<answer<<"\n";else std::cout<<"NONE\n";
        return 0;
    }catch(const std::exception& e){std::cerr<<"Search failed: "<<e.what()<<"\n";return 2;}
}
