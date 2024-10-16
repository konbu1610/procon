#include <bits/stdc++.h>
using namespace std;
#define rep(i,n) REP(i,0,n)
#define REP(i,s,e) for(int i=(s); i<(int)(e); i++)
#define repr(i, n) REPR(i, n, 0)
#define REPR(i, s, e) for(int i=(int)(s-1); i>=(int)(e); i--)
#define all(r) r.begin(),r.end()
#define rall(r) r.rbegin(),r.rend()

typedef long long ll;
typedef vector<int> vi;
typedef vector<ll> vl;

const ll INF = 1e18;
const ll MOD = 1e9 + 7;

template<typename T> T chmax(T& a, const T& b){return a = (a > b ? a : b);}
template<typename T> T chmin(T& a, const T& b){return a = (a < b ? a : b);}

// #define DEBUG_MODE
#ifdef DEBUG_MODE
#define dump(x) cout << #x << " : " << x << " "
#define dumpL(x) cout << #x << " : " << x << '\n'
#define LINE cout << "line : " << __LINE__ << " "
#define LINEL cout << "line : " << __LINE__ << '\n'
#define dumpV(v) cout << #v << " : ["; for(auto& t : v) cout << t << ", "; cout<<"]" << " "
#define dumpVL(v) cout << #v << " : ["; for(auto& t : v) cout << t << ", "; cout<<"]" << endl
#define STOP assert(false)
#else
#define dump(x) 
#define dumpL(x) 
#define LINE 
#define LINEL 
#define dumpV(v) 
#define dumpVL(v) 
#define STOP assert(false)
#endif
 
namespace std {
template<class S, class T>
ostream &operator <<(ostream& out, const pair<S, T>& a) {
    out << '(' << a.first << ", " << a.second << ')';
    return out;
}
}

// [A, B)
template<typename T>
struct SegmentSet {
    using P = pair<T, T>;
    set<P> st;
    void emplace(const T& fi, const T& se) {
        if(fi < se) st.emplace(fi, se);
    }
    void emplace(const P& p) {
        emplace(p.first, p.second);
    }
    
    P find(const T& x) {
        auto it = st.upper_bound({x+1, x});
        if(it == st.begin()) return P{x, x};
        --it;
        if(it -> first <= x && x < it -> second) return *it;
        return P{x, x};
    }

    void merge() {
        if (st.empty()) return ;
        auto cur = st.begin();
        auto nxt = st.begin(); ++nxt;
        while(nxt != st.end()) {
            if(nxt -> first <= cur -> second) {
                pair<T, T> newNode = {cur -> first, max(cur -> second, nxt -> second)};
                st.erase(cur);
                st.erase(nxt);
                cur = nxt = st.insert(newNode).first;
                ++nxt;
            }
            else {
                cur = nxt;
                ++nxt;
            }
        }
    }
};

int main(){
    ll n, m;
    cin >> n >> m;
    using T = tuple<ll, ll>;
    map<ll, vector<ll>> mp;
    rep(i, m) {
        ll x, y;
        cin >> x >> y;
        mp[x].emplace_back(y);
    }

    SegmentSet<ll> white;
    white.emplace(n, n+1);
    
    for(auto&& p: mp) {
        SegmentSet<ll> black;
        for(auto&& v: p.second) black.emplace(v, v+1);
        black.merge();
        dumpVL(black.st);
        SegmentSet<ll> nxt;
        for(auto&& seg: white.st) {
            ll len = seg.second - seg.first;
            if(len > 1) {
                ll x = seg.first, y = seg.second-1;
                auto b1 = black.find(x-1);
                auto b2 = black.find(y+1);
                if(b1.first != b1.second) --x;
                if(b2.first != b2.second) ++y;
                nxt.emplace(x, y+1);
            }
            else {
                ll x = seg.first;
                auto b = black.find(x);
                dumpL(b);
                if(b.first == b.second) {
                    nxt.emplace(seg);
                    auto b1 = black.find(x-1);
                    auto b2 = black.find(x+1);
                    if(b1.first != b1.second) nxt.emplace(x-1, x);
                    if(b2.first != b2.second) nxt.emplace(x+1, x+2);
                }
                else {
                    if(b.first < x) nxt.emplace(x-1, x);
                    if(x+1 < b.second) nxt.emplace(x+1, x+2);
                }
            }
        }
        nxt.merge();
        swap(nxt, white);
        dumpVL(white.st);
    }

    ll ans = 0;
    for(auto&& seg: white.st) {
        ans += seg.second - seg.first;
    }
    cout << ans << endl;

    return 0;
}