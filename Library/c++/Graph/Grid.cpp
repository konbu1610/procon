template <typename T>
struct Grid {
    const int h, w;
    vector<vector<T>> g;
    static constexpr int dir_sz = 4;
    static constexpr int dx[] = { 0, -1, 0, 1 };
    static constexpr int dy[] = { -1, 0, 1, 0 };
    unordered_set<T> ng;
    vector<vi> vis;

    Grid(int h, int w) : h(h), w(w), g(h, vector<T>(w)), vis(h, vi(w)) {}
    Grid(const vector<vector<T>>& g_in) :
        h(g_in.size()),
        w(g_in.empty() ? 0 : g_in[0].size()), // Handle empty g_in for w initialization
        g(g_in) {
    }

    // Constructor for T = char, taking vector<string>
    // This constructor is enabled only if T is char.
    template <typename U = T,
        typename = std::enable_if_t<std::is_same_v<U, char>>>
    Grid(const std::vector<std::string>& s_grid)
        : h(s_grid.size()),
        w(s_grid.empty() ? 0 : s_grid[0].size()), // Handle empty s_grid for w initialization
        g(h, std::vector<char>(w)),// Initialize g as vector<vector<char>>
        vis(h, vi(w)) //
    {
        static_assert(std::is_same_v<T, char>, "This constructor should only be enabled for T=char");
        for (int i = 0; i < h; ++i) {
            for (int j = 0; j < w; ++j) {
                if (j < s_grid[i].length()) {
                    this->g[i][j] = s_grid[i][j];
                }
                else {
                    // If s_grid[i] is shorter than w, g[i][j] will keep its default-initialized value (e.g., '\0').
                    // You might want to fill with a specific padding character or throw an error,
                    // depending on the desired behavior for non-rectangular string inputs.
                    assert(false);
                }
            }
        }
    }
    void set_ng(const vector<T>& v) {
        ng.clear();
        ng = set<T>(all(v));
    }
    template <typename U = T,
        typename = std::enable_if_t<std::is_same_v<U, char>>>
    void set_ng(const string& s) {
        static_assert(std::is_same_v<T, char>, "set ng should only be enabled for T=char");
        ng.clear();
        for (auto&& c : s) ng.emplace(c);
    }
    bool out(int y, int x) const {
        return y < 0 || y >= h || x < 0 || x >= w;
    }
    using P = pair<int, int>;
    vector<P> get_nxts(int y, int x) const {
        vector<P> res;
        rep(i, dir_sz) {
            int ny = y + dy[i], nx = x + dx[i];
            if (out(ny, nx)) continue;
            if (ng.count(g[ny][nx]) == 0) res.emplace_back(ny, nx);
        }
        return res;
    }
    bool dfs(int y, int x, int py, int px) {
        vis[y][x] = 1;
        bool res = false;
        for (auto&& [ny, nx] : get_nxts(y, x)) {
            if (ny == py && nx == px) continue;
            if (g[ny][nx] == 'S') return true;
            if (vis[ny][nx]) continue;
            res |= dfs(ny, nx, y, x);
        }
        return res;
    }
};