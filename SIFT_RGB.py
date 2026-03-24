import cv2
import numpy as np
import argparse


def align_channels_to_ref(ref_path, src_path, output_path, ratio_thresh=0.4, ransac_thresh=3.0):
    """
    使用SIFT对单通道图像进行配准
    ref_path: 参考通道路径（例如 R）
    src_path: 待配准通道路径（例如 G 或 B）
    output_path: 保存对齐后的单通道图
    返回: aligned_img, H, ncc, rmse, inlier_ratio
    """

    # 1. 读取图像
    ref_img = cv2.imread(ref_path, cv2.IMREAD_GRAYSCALE)
    src_img = cv2.imread(src_path, cv2.IMREAD_GRAYSCALE)

    # 2. SIFT关键点检测
    sift = cv2.SIFT_create(
        nfeatures=4000,
        contrastThreshold=0.01,
        edgeThreshold=10,
        sigma=1.2
    )
    kp1, des1 = sift.detectAndCompute(src_img, None)
    kp2, des2 = sift.detectAndCompute(ref_img, None)

    if des1 is None or des2 is None:
        raise ValueError("未检测到关键点，请检查图像质量")

    # 3. 特征匹配
    FLANN_INDEX_KDTREE = 1
    index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
    search_params = dict(checks=50)
    flann = cv2.FlannBasedMatcher(index_params, search_params)
    matches = flann.knnMatch(des1, des2, k=2)
    
    # Lowe比值筛选
    good_matches = [m for m, n in matches if m.distance < ratio_thresh * n.distance]
    print(f"匹配 {src_path} 到 {ref_path}：{len(good_matches)} 个有效匹配点")

    if len(good_matches) < 4:
        raise ValueError("匹配点太少，无法计算单应性矩阵")

    # 4. 计算单应性矩阵
    src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1,1,2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1,1,2)
    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, ransac_thresh)
    inlier_ratio = mask.sum() / len(mask)
    print(f"H:\n{H}")
    print(f"RANSAC内点比例: {inlier_ratio:.4f}")

    # 5. 配准
    height, width = ref_img.shape
    aligned_img = cv2.warpPerspective(src_img, H, (width, height))

    # 6. 评价指标
    def compute_ncc(a, b):
        a = a.astype(np.float32) - np.mean(a)
        b = b.astype(np.float32) - np.mean(b)
        return np.sum(a * b) / (np.sqrt(np.sum(a**2) * np.sum(b**2)) + 1e-8)

    ncc = compute_ncc(aligned_img, ref_img)
    print(f"NCC: {ncc:.4f}")

    def compute_rmse_homography(H, pts_src, pts_dst):
        pts_src_h = np.hstack([pts_src, np.ones((pts_src.shape[0],1))])
        proj = (H @ pts_src_h.T).T
        proj = proj[:, :2] / proj[:, 2:3]
        err = np.linalg.norm(proj - pts_dst, axis=1)
        return np.sqrt(np.mean(err**2))

    rmse = compute_rmse_homography(H, src_pts.reshape(-1,2), dst_pts.reshape(-1,2))
    print(f"RMSE: {rmse:.4f}")

    return aligned_img, H, ncc, rmse, inlier_ratio

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SIFT RGB channel alignment")
    parser.add_argument("--R", required=True, help="R channel file path")
    parser.add_argument("--G", required=True, help="G channel file path")
    parser.add_argument("--B", required=True, help="B channel file path (reference)")
    parser.add_argument("--out", default="RGB_aligned_black.tif", help="Output RGB file path")

    args = parser.parse_args()

    # 配准 R 和 G 通道到 B
    aligned_R, _, _, _, _ = align_channels_to_ref(args.B, args.R, "R_aligned.tif")
    aligned_G, _, _, _, _ = align_channels_to_ref(args.B, args.G, "G_aligned.tif")
    B_img = cv2.imread(args.B, cv2.IMREAD_GRAYSCALE)
    height, width = B_img.shape

    # 创建掩膜：只有对齐的 R/G 非零才保留
    mask_R = (aligned_R > 0)
    mask_G = (aligned_G > 0)
    mask = mask_R & mask_G

    # 生成 RGB 图像
    rgb_img = np.zeros((height, width, 3), dtype=np.uint8)
    rgb_img[..., 2] = aligned_R  # R
    rgb_img[..., 1] = aligned_G  # G
    rgb_img[..., 0] = B_img      # B

    # 未对齐区域置黑
    rgb_img[~mask] = 0

    # 保存最终结果
    cv2.imwrite(args.out, rgb_img)
    print(f"最终 RGB 图像已保存: {args.out}")