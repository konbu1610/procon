/*
    RangeSet
    半開区間で管理
    verify
    ABC380 E
    yukicoder no.674

*/

// hankaikukan
template<typename T>
struct RangeSet {
    using P = pair<T, T>;
    set<P> st;
    const T INF;
    const P NG;
    RangeSet() :INF(numeric_limits<T>::max() / 2), NG(P(INF, INF)) {}

    bool isIntersect(const T& x, const P& p) {
        return p.first <= x && x < p.second;
    }
    bool isIntersect(const P& p1, const P& p2) {
        if (p1.first < p2.first) return isIntersect(p2.first, p1);
        else return isIntersect(p1.first, p2);
    }
    bool isExist(const T& x) {
        auto it = st.lower_bound({ x, INF });
        if (it == st.begin()) return false;
        --it;
        return isIntersect(x, *it);
    }
    P get(const T& x) {
        if (!isExist(x)) return NG;
        auto it = st.lower_bound({ x, INF });
        --it;
        return *it;
    }
    P merge_range(const P& p1, const P& p2) {
        return P{ min(p1.first, p2.first), max(p1.second, p2.second) };
    }
    void add(const P& p) {
        P add = p;
        {
            auto tmp = get(p.first - 1);
            if (tmp != NG) {
                add = merge_range(add, tmp);
                st.erase(tmp);
            }
        }
        {
            auto tmp = get(p.first);
            if (tmp != NG) {
                add = merge_range(add, tmp);
                st.erase(tmp);
            }
        }
        {
            auto tmp = get(p.second - 1);
            if (tmp != NG) {
                add = merge_range(add, tmp);
                st.erase(tmp);
            }
        }
        {
            auto tmp = get(p.second);
            if (tmp != NG) {
                add = merge_range(add, tmp);
                st.erase(tmp);
            }
        }
        erase(add);
        st.insert(add);
    }
    void add(const T& x) {
        add(P{ x, x + 1 });
    }
    void erase(const P& p) {
        if (st.empty())return;
        auto it = st.lower_bound({ p.first, INF });
        if (it == st.begin()) {
            if (!isIntersect(p, *it)) return;
        }
        else {
            --it;
            if (!isIntersect(p, *it)) ++it;
        }
        while (it != st.end() && isIntersect(p, *it)) {
            auto erase_p = *it;
            if (erase_p.first < p.first) st.emplace(erase_p.first, p.first);
            if (p.second < erase_p.second) st.emplace(p.second, erase_p.second);
            st.erase(erase_p);
            it = st.upper_bound(erase_p);
        }
    }
    void erase(const T& x) {
        erase({ x, x + 1 });
    }
};