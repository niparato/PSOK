#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
using U = uint64_t;
int pc(U x) { return __builtin_popcountll(x); }
int bit(U x) { return __builtin_ctzll(x); }
struct Entry { U d=0, s=0; unsigned char value=0; };
struct Game {
    int n; U full; std::vector<U> edges; std::vector<Entry> tt;
    uint64_t nodes=0;
    Game(int n_, std::vector<U> e): n(n_),full((U(1)<<n)-1),edges(e),tt(1<<21) {}
    U hash(U d, U s) {
        U h=d*0x9e3779b97f4a7c15ULL+s*0xbf58476d1ce4e5b9ULL;
        h^=h>>30; h*=0xbf58476d1ce4e5b9ULL; h^=h>>27;
        return h & (tt.size()-1);
    }
    // Return whether Dominator wins, with t=true for Dominator's turn.
    bool win(U d,U s,bool t) {
        ++nodes;
        U kd=d | (U(t)<<63), idx=hash(kd,s);
        Entry &entry=tt[idx];
        if(entry.value && entry.d==kd && entry.s==s) return entry.value==2;
        auto save=[&](bool v){tt[idx]={kd,s,(unsigned char)(v?2:1)};return v;};
        U free=full&~(d|s), forced=0;
        int live=0; int score[62]={};
        for(U e:edges) if(!(e&d)) {
            ++live; U r=e&~s;
            if(!r) return save(false);
            int k=pc(r);
            if(k==1) forced|=r;
            for(U x=r;x;x&=x-1) score[bit(x)]+= k==1?1000:k==2?20:1;
        }
        if(!live) return save(true);
        if(forced) {
            if(!t || pc(forced)>1) return save(false);
            return save(win(d|forced,s,false));
        }
        if(!free) return save(false); // Unreachable nonterminal full board.
        std::vector<int> moves;
        for(U x=free;x;x&=x-1) moves.push_back(bit(x));
        std::sort(moves.begin(),moves.end(),[&](int a,int b){return score[a]>score[b];});
        for(int v:moves) {
            bool w=t?win(d|(U(1)<<v),s,false):win(d,s|(U(1)<<v),true);
            if(w==t) return save(t);
        }
        return save(!t);
    }
    U split() {
        // A partition into >=2 TDS exists iff a two-colouring has both colours
        // in every open neighbourhood. Fixing vertex zero's colour is harmless.
        for(U x=0;x<=full;x+=2) {
            bool ok=true;
            for(U e:edges) if(!(e&x) || !(e&~x)) {ok=false;break;}
            if(ok) return x;
        }
        return 0;
    }
};
int main() {
    int n; if(!(std::cin>>n) || n<1 || n>62) return 2;
    std::vector<U> edges(n);
    for(U &e:edges) if(!(std::cin>>e)) return 2;
    Game g(n,edges);
    U colouring=g.split();
    bool dw=g.win(0,0,true), sw=g.win(0,0,false);
    if(!dw && sw) return 3;
    std::cout<<(sw?'D':dw?'N':'S')<<(colouring?'2':'1')<<" "<<colouring<<"\n";
    std::cerr<<"nodes "<<g.nodes<<"\n";
}
