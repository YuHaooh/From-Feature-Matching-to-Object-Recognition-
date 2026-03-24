import cv2
import numpy as np
import argparse

# ------------------------------
# uint8转换
# ------------------------------
def normalize_to_uint8(img):

    if img.dtype == np.uint8:
        return img

    img = img.astype(np.float32)
    img = (img - img.min()) / (img.max() - img.min() + 1e-6)

    return (img * 255).astype(np.uint8)


# ------------------------------
# SIFT匹配
# ------------------------------
def sift_match(img1, img2):

    sift = cv2.SIFT_create(
        nfeatures=20000,
        contrastThreshold=0.01,
        edgeThreshold=15,
        sigma=1.2
    )

    kp1, des1 = sift.detectAndCompute(img1, None)
    kp2, des2 = sift.detectAndCompute(img2, None)

    FLANN_INDEX_KDTREE = 1
    index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=8)
    search_params = dict(checks=100)

    flann = cv2.FlannBasedMatcher(index_params, search_params)

    matches = flann.knnMatch(des1, des2, k=2)

    good = []

    for m, n in matches:
        if m.distance < 0.7 * n.distance:
            good.append(m)

    if len(good) < 10:
        return None

    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1,1,2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1,1,2)

    H, mask = cv2.findHomography(
        src,
        dst,
        cv2.RANSAC,
        1.5
    )

    return H


# ------------------------------
# 主配准函数
# ------------------------------
def align_ms_to_pan(pan_path, ms_path, out_path):

    print("Reading images...")

    pan = cv2.imread(pan_path, cv2.IMREAD_UNCHANGED)
    ms  = cv2.imread(ms_path, cv2.IMREAD_UNCHANGED)

    pan_gray = normalize_to_uint8(pan)
    pan_gray = pan_gray if pan_gray.ndim == 2 else cv2.cvtColor(pan_gray, cv2.COLOR_BGR2GRAY)

    ms_gray = normalize_to_uint8(ms)
    ms_gray = cv2.cvtColor(ms_gray, cv2.COLOR_BGR2GRAY)

    # ------------------------------
    # MS 放大到 PAN 尺寸
    # ------------------------------

    print("Upsampling MS to PAN resolution...")

    ms_up = cv2.resize(
        ms,
        (pan.shape[1], pan.shape[0]),
        interpolation=cv2.INTER_CUBIC
    )

    ms_up_gray = cv2.resize(
        ms_gray,
        (pan.shape[1], pan.shape[0]),
        interpolation=cv2.INTER_CUBIC
    )

    H_pan, W_pan = pan.shape[:2]

    result = np.zeros_like(ms_up)

    # ------------------------------
    # 分块
    # ------------------------------

    scale = pan.shape[1] / ms.shape[1]   # 4

    tile_w = 4096

    for x in range(0, pan.shape[1], tile_w):

        x_end = min(x + tile_w, pan.shape[1])

        print("Tile:", x, x_end)

        # PAN tile
        pan_tile = pan_gray[:, x:x_end]

        # 对应 MS 区域
        ms_x = int(x / scale)
        ms_x_end = int(x_end / scale)

        ms_tile = ms_gray[:, ms_x:ms_x_end]

        # 把 MS tile 放大到 PAN tile 尺寸
        ms_tile_up = cv2.resize(
            ms_tile,
            (pan_tile.shape[1], pan_tile.shape[0]),
            interpolation=cv2.INTER_CUBIC
        )

        H = sift_match(ms_tile_up, pan_tile)

        if H is None:
            continue

        # 对原 MS 做 warp
        ms_tile_color = ms[:, ms_x:ms_x_end]

        ms_tile_color_up = cv2.resize(
            ms_tile_color,
            (pan_tile.shape[1], pan_tile.shape[0]),
            interpolation=cv2.INTER_CUBIC
        )

        warped = cv2.warpPerspective(
            ms_tile_color_up.astype(np.float32),
            H,
            (pan_tile.shape[1], pan_tile.shape[0])
        )

        result[:, x:x_end] = warped

    cv2.imwrite(out_path, result)

    print("Finished →", out_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SIFT MS to PAN alignment")
    parser.add_argument("--pan", required=True, help="PAN image file path")
    parser.add_argument("--ms", required=True, help="MS image file path")
    parser.add_argument("--out", default="registered.tif", help="Output registered MS file path")

    args = parser.parse_args()
    align_ms_to_pan(args.pan, args.ms, args.out)