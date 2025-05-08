template<typename T>
vector<vector<T>> rotateVV(const vector<vector<T>>& v) {
    using V = vector<T>;
    using VV = vector<vector<T>>;
    int h = v.size();
    if (h == 0) return VV();
    int w = v[0].size();
    VV res(h, V(w));
    function<void(int, int, int, int)> dfs = [&](
        int sy, int ty, int sx, int tx)
    {
        int dy = ty - sy, dx = tx - sx;
        if (min(dy, dx) <= 1) return;
        {
            rep(i, dx - 1) res[sy][sx + i + 1] = v[sy][sx + i];
            rep(i, dx - 1) res[ty - 1][sx + i] = v[ty - 1][sx + i + 1];
            rep(i, dy - 1) res[sy + i + 1][tx - 1] = v[sy + i][tx - 1];
            rep(i, dy - 1) res[sy + i][sx] = v[sy + i + 1][sx];
        }
        dfs(sy + 1, ty - 1, sx + 1, tx - 1);
    };
    dfs(0, h, 0, w);
    return res;
}

template <typename T>
vector<vector<T>> shiftVV(const vector<vector<T>>& v, int dy, int dx) {
    int h = v.size(), w = v[0].size();
    vector<vector<T>> res(h, vector<T>(w));
    rep(y, h) rep(x, w) {
        int ny = (y + dy + h) % h, nx = (x + dx + w) % w;
        res[ny][nx] = v[y][x];
    }
    return res;
}

template<typename T>
vector<T> rotateVec2D(const vector<T>& v) {
    int h = v.size(), w = v[0].size();
    vector<T> res(w, T(h, 0));
    rep(i, h) rep(j, w) {
        res[j][h - i - 1] = v[i][j];
    }
    return res;
}