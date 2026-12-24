"""Gán đơn cho bưu cục gần nhất dọc quốc lộ (GHN): vị trí chèn rồi so hai bưu cục hai bên."""
from bisect import bisect_left, bisect_right


def nearest(posts, km):
    """(tên, khoảng cách km) của bưu cục gần km nhất; cách đều thì chọn bưu cục km nhỏ hơn; list rỗng trả None."""
    if not posts:
        return None
    i = bisect_left(posts, km, key=lambda p: p[0])
    if i == 0:
        return (posts[0][1], abs(posts[0][0] - km))
    if i == len(posts):
        return (posts[-1][1], abs(posts[-1][0] - km))
    left = posts[i - 1]
    right = posts[i]
    d_left = abs(km - left[0])
    d_right = abs(right[0] - km)
    if d_left <= d_right:
        return (left[1], d_left)
    return (right[1], d_right)


def within(posts, km, radius):
    """List tên bưu cục trong đoạn [km - radius, km + radius], theo km tăng dần; bán kính âm trả thông báo."""
    if radius < 0:
        return f"Bán kính không hợp lệ: {radius}"
    if not posts:
        return []
    lo = bisect_left(posts, km - radius, key=lambda p: p[0])
    hi = bisect_right(posts, km + radius, key=lambda p: p[0])
    return [p[1] for p in posts[lo:hi]]


def assign(posts, orders):
    """Dòng gán cho từng đơn (mã, km): "<mã> -> <bưu cục> (<d> km)"; dữ liệu sai in lý do."""
    result = []
    for code, km in orders:
        if km < 0:
            result.append(f"{code} -> km không hợp lệ: {km}")
        elif not posts:
            result.append(f"{code} -> Chưa có bưu cục")
        else:
            name, dist = nearest(posts, km)
            result.append(f"{code} -> {name} ({dist:g} km)")
    return result


if __name__ == "__main__":
    posts = [(12.0, "Thủ Đức"), (27.5, "Dĩ An"), (31.5, "Biên Hòa"), (60.0, "Trảng Bom"), (95.0, "Dầu Giây")]
    orders = [("GH301", 5.0), ("GH302", 29.5), ("GH303", 31.5), ("GH304", 70.0), ("GH305", 140.0), ("GH306", -3.0)]
    for line in assign(posts, orders):
        print(line)
    print(within(posts, 30.0, 4.0))
    print(within(posts, 30.0, 1.5))
    print(within(posts, 30.0, -1))
    print(assign([], [("GH307", 10.0)]))
