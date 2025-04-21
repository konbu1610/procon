/*
    RangeSet
    半開区間で管理
    verify
    ABC385 D
    ABC380 E
    ABC364 F
    ABC311 B
    ABC325 D
    ABC256 D
    yukicoder no.674

    [l, m)と[m, r)をマージしたくない時はintersectのx<=rをx < r にする!!
*/

// hankaikukan
template<typename T>
struct RangeSet {
    map<T, T> mp;
    using P = pair<T, T>;
    const T INF;
    const P NG;
    RangeSet() :INF(numeric_limits<T>::max() / 2), NG(INF, INF) {}

    bool intersect(const T& x, const T& l, const T& r) {
        return l <= x && x <= r;
    }
    bool intersect(const T& l, const T& r, const T& L, const T& R) {
        return intersect(l, L, R) || intersect(L, l, r);
    }
    bool intersect(const T& x, const P& p) {
        return intersect(x, p.first, p.second);
    }
    bool intersect(const P& p1, const P& p2) {
        return intersect(p1.first, p1.second, p2.first, p2.second);
    }
    P merged_range(const P& p1, const P& p2) {
        return P{ min(p1.first, p2.first), max(p1.second, p2.second) };
    }

    P get(const T& x) {
        auto it = mp.upper_bound(x);
        if (it != mp.begin()) {
            --it;
            if (x < it->second) return *it;
        }
        return NG;
    }
    void add(T l, T r) {
        auto it = mp.upper_bound(l);
        if (it != mp.begin()) --it;
        while (it != mp.end() && it->first <= r) {
            if (intersect(l, r, it->first, it->second)) {
                chmin(l, it->first);
                chmax(r, it->second);
                it = mp.erase(it);
            }
            else ++it;
        }
        mp[l] = r;
    }
    void add(const P& p) {
        T l = p.first, r = p.second;
        add(l, r);

    }
    void add(const T& x) {
        add(x, x + 1);
    }
    void erase(const P& p) {
        T l = p.first, r = p.second;
        auto it = mp.upper_bound(l);
        if (it != mp.begin()) --it;
        vector<P> adds;
        while (it != mp.end() && it->first <= r) {
            if (intersect(l, r, it->first, it->second)) {
                if (it->first < l) adds.emplace_back(it->first, l);
                if (r < it->second) adds.emplace_back(r, it->second);
                it = mp.erase(it);
            }
            else ++it;
        }
        for (auto&& a : adds) mp[a.first] = a.second;
    }
    void erase(const T& x) {
        erase({ x, x + 1 });
    }
    int count_intersect(const P& p) {
        T l = p.first, r = p.second;
        int res = 0;
        auto it = mp.upper_bound(l);
        if (it != mp.begin()) --it;
        while (it != mp.end() && it->first < r) {
            if ((l <= it->first && it->first < r) || (it->first <= l && l < it->second)) res++;
            ++it;
        }
        return res;
    }
    P lower(const T& x) {
        auto p = get(x);
        if (p != NG) return p;
        auto it = mp.upper_bound(x);
        if (it == mp.end()) return  NG;
        return *it;
    }
    vector<P> get_all() const {
        vector<P> res;
        for (auto&& p : mp) res.emplace_back(p);
        return res;
    }
};