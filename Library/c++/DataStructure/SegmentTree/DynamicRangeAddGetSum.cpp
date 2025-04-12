/*
    verify
    aoj DSL 2G
    ABC153F
*/

using ull = unsigned long long;


constexpr ll initVal = 0LL;     //TODO: fix type and value
constexpr ll initLazy = 0LL;    //TODO: fix type and value
template <typename T>
struct Node {
    T val;
    T lazy;
    ull l, r;
    Node<T>* l_node = nullptr;
    Node<T>* r_node = nullptr;
    Node(ull l, ull r, const T& val = initVal) : l(l), r(r), val(val), lazy(initLazy) {}
    T getVal() {
        return val + lazy * (r - l); //TODO: fix
    }
    T f1(const T& a, const T& b) {
        return a + b;               //TODO: fix
    }
    T f2(const T& a, const T& b) {
        return a + b;                       //TODO: fix
    }
    void push() {
        if (r - l > 1) {
            auto m = (l + r) / 2;
            {
                if (l_node == nullptr) l_node = new Node(l, m);
                if (lazy != initLazy) l_node->lazy = f2(l_node->lazy, this->lazy);
            }
            {
                if (r_node == nullptr) r_node = new Node(m, r);
                if (lazy != initLazy) r_node->lazy = f2(r_node->lazy, this->lazy);
            }
        }
        val = getVal();
        lazy = initLazy;
    }
    void fix() {
        if (r - l == 1) return;
        val = f1(l_node->getVal(), r_node->getVal());
    }
    T query(ull qL, ull qR) {
        if (qR <= l || r <= qL) return initVal;
        if (qL <= l && r <= qR) return getVal();
        if (r - l == 1)  return getVal();

        push();
        T l_val = l_node->query(qL, qR), r_val = r_node->query(qL, qR);
        return f1(l_val, r_val);
    }
    void update(ull uL, ull uR, const T& uVal) {
        if (uR <= l || r <= uL) return;
        if (uL <= l && r <= uR) lazy = f2(lazy, uVal);
        else {
            push();
            l_node->update(uL, uR, uVal);
            r_node->update(uL, uR, uVal);
            fix();
        }
    }
    // 全体が単調である必要あり！！ 条件を満たすギリギリのindexを返す [0,1)が条件を満たさない場合はnumeric_limits<ull>::max()を返す
    // ooooooxxxxxx
    // -----Lここのidxを返す！！
    ull max_right(const function<bool(T)>& f, T sum = 0) {
        auto v = getVal();
        if (f(v + sum)) return r - 1;
        if (r - l == 1) return l - 1;

        push();
        T l_val = l_node->getVal(), r_val = r_node->getVal();
        if (!f(l_val + sum)) return l_node->max_right(f, sum);
        sum += l_val;
        if (!f(r_val + sum)) return r_node->max_right(f, sum);
        return l - 1;
    }
};

template <typename T>
struct DynamicLazySegTree {
    Node<T> root;
    DynamicLazySegTree(ull l, ull r, const T& val) : root(l, r, val) {}
    T query(ull l, ull r) {
        return root.query(l, r);
    }
    void update(ull l, ull r, const T& val) {
        root.update(l, r, val);
    }
};

/*
template<typename T>
struct DL_segtree {
    const T initVal, initLazy;
    using ull = unsigned long long;
    struct Node {
        T val, lazy;
        ull l, r;
        int l_id, r_id;
        Node(ull l, ull r, const T& initVal, const T& initLazy) : l(l), r(r), val(initVal), lazy(initLazy), l_id(-1), r_id(-1) {}
        T getVal() {
            return val + lazy * (r - l); //TODO: fix
        }
        static T f1(const T& a, const T& b) {
            return a + b;               //TODO: fix
        }
        static T f2(const T& a, const T& b) {
            return a + b;               //TODO: fix
        }
    };
    vector<Node> nodes;
    int newNode(ull l, ull r) {
        int res = nodes.size();
        nodes.emplace_back(l, r, initVal, initLazy);
        return res;
    }
    DL_segtree(ull l, ull r, const T& initVal, const T& initLazy) :initVal(initVal), initLazy(initLazy) {
        nodes.clear();nodes.reserve(2e6);
        newNode(l, r);
    }
    T query(ull l, ull r) {
        return query(0, l, r);
    }
    void update(ull l, ull r, const T& val) {
        update(0, l, r, val);
    }


    void push(int cur) {
        const auto l = nodes[cur].l, r = nodes[cur].r;
        if (r - l > 1) {
            auto m = (l + r) / 2;
            {
                if (nodes[cur].l_id == -1) nodes[cur].l_id = newNode(l, m);
                if (nodes[cur].lazy != initLazy) nodes.back().lazy = Node::f2(nodes.back().lazy, nodes[cur].lazy);
            }
            {
                if (nodes[cur].r_id == -1) nodes[cur].r_id = newNode(m, r);
                if (nodes[cur].lazy != initLazy) nodes.back().lazy = Node::f2(nodes.back().lazy, nodes[cur].lazy);
            }
        }
        nodes[cur].val = nodes[cur].getVal();
        nodes[cur].lazy = initLazy;
    }
    void fix(int cur) {
        const auto l = nodes[cur].l, r = nodes[cur].r;
        if (r - l == 1) return;
        nodes[cur].val = Node::f1(nodes[nodes[cur].l_id].getVal(), nodes[nodes[cur].r_id].getVal());
    }
    T query(int cur, ull qL, ull qR) {
        const auto l = nodes[cur].l, r = nodes[cur].r;
        if (qR <= l || r <= qL) return initVal;
        if (qL <= l && r <= qR) return nodes[cur].getVal();
        if (r - l == 1)  return nodes[cur].getVal();

        push(cur);
        T l_val = query(nodes[cur].l_id, qL, qR), r_val = query(nodes[cur].r_id, qL, qR);
        return Node::f1(l_val, r_val);
    }
    void update(int cur, ull uL, ull uR, const T& uVal) {
        const auto l = nodes[cur].l, r = nodes[cur].r;
        if (uR <= l || r <= uL) return;
        if (uL <= l && r <= uR) nodes[cur].lazy = Node::f2(nodes[cur].lazy, uVal);
        else {
            push(cur);
            update(nodes[cur].l_id, uL, uR, uVal);
            update(nodes[cur].r_id, uL, uR, uVal);
            fix(cur);
        }
    }
};
*/