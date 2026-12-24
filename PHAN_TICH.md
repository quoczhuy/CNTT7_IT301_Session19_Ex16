# Phân tích và thiết kế: gán đơn cho bưu cục gần nhất

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `nearest(posts, km)` | `posts`: `list[tuple[float, str]]` đã xếp tăng dần theo `km`; `km`: `float` | `tuple[str, float]` `(tên, khoảng cách)` gần nhất; cách đều chọn bưu cục có `km` nhỏ hơn | `posts` rỗng trả `None`; `km` trước bưu cục đầu trả `posts[0]`; `km` sau bưu cục cuối trả `posts[-1]` |
| `within(posts, km, radius)` | `posts`: `list[tuple[float, str]]`; `km`: `float`; `radius`: `float` | `list[str]` tên bưu cục trong `[km - radius, km + radius]` theo `km` tăng dần | `radius < 0` trả `"Bán kính không hợp lệ: <radius>"`; `posts` rỗng hoặc không có bưu cục nào trả `[]` |
| `assign(posts, orders)` | `posts`: `list[tuple[float, str]]`; `orders`: `list[tuple[str, float]]` | `list[str]` dạng `"<mã> -> <bưu cục> (<d> km)"` (khoảng cách dùng `:g`) | `km < 0` in `"<mã> -> km không hợp lệ: <km>"`; `posts` rỗng in `"<mã> -> Chưa có bưu cục"` |

## 2. Vì sao chỉ cần hai ứng viên

Danh sách `posts` đã được sắp xếp tăng dần theo `km`. Khi dùng `i = bisect_left(posts, km, key=lambda p: p[0])`, mọi bưu cục từ `0` đến `i - 1` đều có `km_p < km` (tăng dần tới `posts[i - 1]`), nên bưu cục gần `km` nhất ở phía bên trái bắt buộc là `posts[i - 1]`. Tương tự, mọi bưu cục từ `i` đến `n - 1` đều có `km_p >= km` (tăng dần từ `posts[i]`), nên bưu cục gần `km` nhất ở phía bên phải bắt buộc là `posts[i]`. Do đó không cần duyệt toàn bộ danh sách, chỉ cần so sánh tối đa 2 ứng viên `posts[i - 1]` và `posts[i]`.

| Đơn (km) | Vị trí chèn i | posts[i − 1] | posts[i] | Kết quả |
|---|---|---|---|---|
| GH301 (5.0) | 0 | (không có) | (12.0, "Thủ Đức") | Thủ Đức (7 km) |
| GH302 (29.5) | 2 | (27.5, "Dĩ An") | (31.5, "Biên Hòa") | Dĩ An (2 km) |
| GH303 (31.5) | 2 | (27.5, "Dĩ An") | (31.5, "Biên Hòa") | Biên Hòa (0 km) |
| GH304 (70.0) | 4 | (60.0, "Trảng Bom") | (95.0, "Dầu Giây") | Trảng Bom (10 km) |
| GH305 (140.0) | 5 | (95.0, "Dầu Giây") | (không có) | Dầu Giây (45 km) |
| GH306 (-3.0) | — | — | — | km không hợp lệ: -3.0 |

## 3. Giải thuật nearest và lưu đồ

1. Nếu `posts` rỗng, trả về `None`.
2. Tìm vị trí chèn `i = bisect_left(posts, km, key=lambda p: p[0])`.
3. Nếu `i == 0`, trả về `(posts[0][1], abs(posts[0][0] - km))` (tránh truy cập `posts[-1]`).
4. Nếu `i == len(posts)`, trả về `(posts[-1][1], abs(posts[-1][0] - km))`.
5. Tính `d_left = abs(km - posts[i - 1][0])` và `d_right = abs(posts[i][0] - km)`.
6. Nếu `d_left <= d_right` (bao gồm trường hợp bằng nhau, ưu tiên `km` nhỏ hơn), trả về `(posts[i - 1][1], d_left)`; ngược lại trả về `(posts[i][1], d_right)`.

```mermaid
flowchart TD
    A["Bắt đầu nearest(posts, km)"] --> B{"posts rỗng?"}
    B -- "Có" --> C["Trả về None"]
    B -- "Không" --> D["i = bisect_left(posts, km, key=...)"]
    D --> E{"i == 0?"}
    E -- "Có" --> F["Trả về posts[0]"]
    E -- "Không" --> G{"i == len(posts)?"}
    G -- "Có" --> H["Trả về posts[-1]"]
    G -- "Không" --> I["So sánh d_left và d_right"]
    I --> J{"d_left <= d_right?"}
    J -- "Có" --> K["Trả về posts[i - 1]"]
    J -- "Không" --> L["Trả về posts[i]"]
```

## 4. Hai biên của within

Đoạn cần lấy là `[km - radius, km + radius]` gồm cả hai biên:
- Biên trái dùng `bisect_left(posts, km - radius, key=lambda p: p[0])` để lấy chỉ số đầu tiên có `km_p >= km - radius` (bao gồm cả bưu cục nằm đúng tại `km - radius`).
- Biên phải dùng `bisect_right(posts, km + radius, key=lambda p: p[0])` để lấy chỉ số đầu tiên có `km_p > km + radius` (nhờ vậy `posts[lo:hi]` bao gồm cả bưu cục nằm đúng tại `km + radius`).

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `nearest(POSTS, 0.0)` | `("Thủ Đức", 12.0)` | `("Thủ Đức", 12.0)` |
| `nearest(POSTS, 500.0)` | `("Dầu Giây", 405.0)` | `("Dầu Giây", 405.0)` |
| `nearest(POSTS, 29.5)` | `("Dĩ An", 2.0)` | `("Dĩ An", 2.0)` |
| `nearest([], 9.0)` | `None` | `None` |
| `within(POSTS, 30.0, 2.5)` | `["Dĩ An", "Biên Hòa"]` | `["Dĩ An", "Biên Hòa"]` |
| `within(POSTS, 30.0, -1)` | `"Bán kính không hợp lệ: -1"` | `"Bán kính không hợp lệ: -1"` |
| `assign([], [("GH307", 10.0)])` | `["GH307 -> Chưa có bưu cục"]` | `["GH307 -> Chưa có bưu cục"]` |

## 6. Độ phức tạp

- `nearest(posts, km)`: $O(\log n)$ thời gian cho tìm kiếm nhị phân bằng `bisect_left` với tham số `key`, và $O(1)$ bộ nhớ phụ.
  - *Lưu ý:* Nếu tạo trước một list `kms = [p[0] for p in posts]` bên trong mỗi lần gọi `nearest`, thao tác đó tốn $O(n)$ thời gian và $O(n)$ bộ nhớ, làm mất lợi thế $O(\log n)$ của `bisect`. Dùng `key=lambda p: p[0]` trực tiếp trên `posts` giữ nguyên độ phức tạp $O(\log n)$.
- `within(posts, km, radius)`: $O(\log n + k)$ thời gian (với $k$ là số bưu cục trong bán kính) và $O(k)$ bộ nhớ cho kết quả.
- `assign(posts, orders)`: $O(m \log n)$ thời gian với $m$ là số đơn và $n$ là số bưu cục.
