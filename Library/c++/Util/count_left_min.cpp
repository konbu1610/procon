template <typename T>
vector<ll> count_left_min(const vector<T>& a) {
    int n = a.size();
    vi idx(n);
    rep(i, n) idx[i] = i;
    sort(all(idx), [&](int idx_i, int idx_j) {
        return a[idx_i] != a[idx_j] ? a[idx_i] < a[idx_j] : idx_i > idx_j;
    });
    segtree<ll, [](ll a, ll b) { return a + b; }, []() { return 0LL; }> seg(n);
    vector<ll> res(n);
    for (auto&& i : idx) {
        if (i > 0) res[i] = seg.prod(0, i);
        seg.set(i, 1);
    }
    return res;
}
