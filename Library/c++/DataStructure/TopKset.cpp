/*

    上位K個を保持するmultiset
    verify
        ABC475E https://atcoder.jp/contests/abc475/submissions/81460017
        ABC281E https://atcoder.jp/contests/abc281/submissions/81461420
        ABC306E https://atcoder.jp/contests/abc306/submissions/81463735


*/

// 上位K個を保持するset
// デフォルトは「小さい順に上位K個」を保持
// 「大きい順に上位K個」にしたい場合は CMP = std::greater<T> を指定
template <typename T, typename CMP = std::less<T>,
          typename SumT = std::conditional_t<std::is_floating_point_v<T>, T, long long>>
struct TopKSet {
    std::multiset<T, CMP> top, bottom;
    size_t K;
    SumT top_sum = 0;
    SumT bottom_sum = 0;
    CMP cmp;

    explicit TopKSet(size_t k = 0) : K(k) {}

    void add(const T& x) {
        top.emplace(x);
        if constexpr (std::is_arithmetic_v<T>) top_sum += x;
        fix();
    }

    bool erase(const T& x) {
        if (auto it = bottom.find(x); it != bottom.end()) {
            if constexpr (std::is_arithmetic_v<T>) bottom_sum -= *it;
            bottom.erase(it);
            return true;
        }
        if (auto it = top.find(x); it != top.end()) {
            if constexpr (std::is_arithmetic_v<T>) top_sum -= *it;
            top.erase(it);
            fix();
            return true;
        }
        return false;
    }

    // K の値を動的に変更したい場合に使用
    void set_k(size_t new_k) {
        K = new_k;
        fix();
    }

    bool is_top(const T& x) const { return top.find(x) != top.end(); }
    bool is_bottom(const T& x) const { return bottom.find(x) != bottom.end(); }
    bool is_top_only(const T& x) const { return !is_bottom(x) && is_top(x); }
    bool is_bottom_only(const T& x) const { return !is_top(x) && is_bottom(x); }

    size_t size() const { return top.size() + bottom.size(); }
    bool empty() const { return top.empty() && bottom.empty(); }

    // top 内の最良値（先頭）と境界値（末尾）※ top が空でないこと
    const T& top_first() const { return *top.begin(); }
    const T& top_last() const { return *std::prev(top.end()); }

private:
    void fix() {
        while (top.size() > K) {
            auto node = top.extract(std::prev(top.end()));
            if constexpr (std::is_arithmetic_v<T>) {
                top_sum -= node.value();
                bottom_sum += node.value();
            }
            bottom.insert(std::move(node));
        }
        while (!bottom.empty() && top.size() < K) {
            auto node = bottom.extract(bottom.begin());
            if constexpr (std::is_arithmetic_v<T>) {
                bottom_sum -= node.value();
                top_sum += node.value();
            }
            top.insert(std::move(node));
        }
        while (!top.empty() && !bottom.empty() && cmp(*bottom.begin(), *std::prev(top.end()))) {
            auto n1 = top.extract(std::prev(top.end()));
            auto n2 = bottom.extract(bottom.begin());
            if constexpr (std::is_arithmetic_v<T>) {
                top_sum += n2.value() - n1.value();
                bottom_sum += n1.value() - n2.value();
            }
            bottom.insert(std::move(n1));
            top.insert(std::move(n2));
        }
    }
};
