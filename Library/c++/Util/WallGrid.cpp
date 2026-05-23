/*


    verify
    ABC273D
    ABC370D
    ABC241F

*/

template<typename T>
struct WallGrid {
    unordered_map<T, set<T>> x_to_y;
    unordered_map<T, set<T>> y_to_x;
    const T inf;
    WallGrid():inf(numeric_limits<T>::max()/2) {}

    void addWall(T y, T x) {
        x_to_y[x].emplace(y);
        y_to_x[y].emplace(x);
    }
    void eraseWall(T y, T x) {
        x_to_y[x].erase(y);
        y_to_x[y].erase(x);
    }
    bool isWall(T y, T x) const{
        return x_to_y.count(x) && x_to_y.at(x).count(y);
    }

    T next_x(T y, T x) const {
        return next_p2(y, x, y_to_x);
    }
    T prev_x(T y, T x) const {
        return prev_p2(y, x, y_to_x);
    }
    T next_y(T y, T x) const {
        return next_p2(x, y, x_to_y);
    }
    T prev_y(T y, T x) const {
        return prev_p2(x, y, x_to_y);
    }
    vector<pair<T, T>> neighborWall(T y, T x) {
        vector<pair<T, T>> res;
        T nx = next_x(y, x), px = prev_x(y, x);
        T ny = next_y(y, x), py = prev_y(y, x);
        if(nx != inf) res.emplace_back(y, nx);
        if(px != inf) res.emplace_back(y, px);
        if(ny != inf) res.emplace_back(ny, x);
        if(py != inf) res.emplace_back(py, x);
        return res;
    }
    vector<pair<T, T>> neighborFloar(T y, T x) {
        vector<pair<T, T>> res;
        T nx = next_x(y, x), px = prev_x(y, x);
        T ny = next_y(y, x), py = prev_y(y, x);
        if(nx != inf) res.emplace_back(y, nx-1);
        if(px != inf) res.emplace_back(y, px+1);
        if(ny != inf) res.emplace_back(ny-1, x);
        if(py != inf) res.emplace_back(py+1, x);
        return res;
    }
private:
    // upper p2
    T next_p2(T p1, T p2, const unordered_map<T, set<T>>& mp) const {
        if(mp.count(p1) == 0) return inf;
        auto& st = mp.at(p1);
        auto it = st.upper_bound(p2);
        if(it == st.end()) return inf;
        return *it;  
    }
    T prev_p2(T p1, T p2, const unordered_map<T, set<T>>& mp) const {
        if(mp.count(p1) == 0) return inf;
        auto& st = mp.at(p1);
        auto it = st.lower_bound(p2);
        if(it == st.begin()) return inf;
        --it;
        return *it;  
    }
};



