/*
    verify
    diameteor:ABC361 E
    LCA: ABC014D
*/
template<typename T>
struct Tree {
    const int V;
    int root;
    const T INF = 1e18;
    struct Edge {
        int to;
        T weight;
    };
    vector<vector<Edge>> es;
    vector<vector<int>> parent;
    vector<int> depth;
    vector<T> dist;
    vector<int> size;
    Tree(int V, int MAX_LOG = 20) : V(V), es(V), parent(MAX_LOG, vector<int>(V)), depth(V), dist(V), root(0), size(V) {}
    void add_edge(int a, int b, T c) {
        es[a].emplace_back(b, c);
        es[b].emplace_back(a, c);
    }
    void dfs_depth(int cur, int par, int d) {
        parent[0][cur] = par;
        depth[cur] = d;
        for (auto& [to, cost] : es[cur]) if (to != par) {
            dfs_depth(to, cur, d + 1);
        }
    }
    void dfs_dist(int cur, int par) {
        for (auto [to, cost] : es[cur]) if (to != par) {
            dist[to] = dist[cur] + cost;
            dfs_dist(to, cur);
            size[cur] += size[to];
        }
    }
    void set_root(int _root) {
        root = _root;
        size = vector<int>(V, 1);
        dfs_depth(root, -1, 0);
        for (int k = 0; k + 1 < parent.size(); ++k) {
            for (int v = 0; v < V; ++v) {
                if (parent[k][v] < 0) parent[k + 1][v] = -1;
                else parent[k + 1][v] = parent[k][parent[k][v]];
            }
        }
        dist[root] = 0;
        dfs_dist(root, -1);
    }
    int lca(int u, int v) {
        if (depth[u] > depth[v]) swap(u, v);
        for (int k = 0; k < parent.size(); ++k) {
            if (((depth[v] - depth[u]) >> k) & 1) {
                v = parent[k][v];
            }
        }
        if (u == v) return u;
        for (int k = parent.size() - 1; k >= 0; --k) {
            if (parent[k][u] != parent[k][v]) {
                u = parent[k][u];
                v = parent[k][v];
            }
        }
        return parent[0][u];
    }
    T distance(int u, int v) {
        return dist[u] + dist[v] - 2 * dist[lca(u, v)];
    }
    pair<T, pair<int, int>> diameter() {
        int p = root;
        rep(i, V) if (dist[i] > dist[p]) p = i;
        T d = 0;
        int q = p;
        rep(i, V) if (distance(p, i) > distance(p, q)) q = i;
        return { distance(p, q), {p, q} };
    }
};