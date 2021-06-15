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

#define DEBUG_MODE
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
#define mp make_pair
 
namespace std {
template<class S, class T>
ostream &operator <<(ostream& out, const pair<S, T>& a) {
    out << '(' << a.first << ", " << a.second << ')';
    return out;
}
}

// [A, B)
template<typename T>
void mergeSet(set<pair<T, T>>& st) {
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

int main(){
    using P = pair<int, int>;
    set<P> st;
    st.emplace(0, 3);
    st.emplace(1, 2);
    st.emplace(3, 7);
    st.emplace(19, 29);


    dumpVL(st);
    mergeSet(st);
    dumpVL(st);
    return 0;
}