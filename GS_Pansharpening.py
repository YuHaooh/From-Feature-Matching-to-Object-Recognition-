from osgeo import gdal
import numpy as np
import argparse

# -------------------------------------------------
# Resample MS image to PAN resolution
# -------------------------------------------------

def resample_ms_to_pan(ms_ds, pan_ds, out_path="result_img/MS_resampled.tif"):
    pan_w, pan_h = pan_ds.RasterXSize, pan_ds.RasterYSize

    tmp_ds = gdal.Warp(
        out_path,
        ms_ds,
        format="GTiff",
        width=pan_w,
        height=pan_h,
        resampleAlg=gdal.GRA_Bilinear
    )
    ms = tmp_ds.ReadAsArray().astype(np.float32)

    return ms

def compute_pan_prime(ms, weights): 
    w = np.array(weights, dtype=np.float32)[:, None, None] 
    
    return np.sum(ms[:3] * w, axis=0)

# -------------------------------------------------
# Gram–Schmidt orthogonalization
# -------------------------------------------------

def gram_schmidt(ms_block):
    """
    对输入的数据块进行 GS 正交化。
    ms_block[0] 应为模拟泛全色波段 (Pan_prime)。
    """
    bands, h, w = ms_block.shape
    U = np.zeros_like(ms_block, dtype=np.float32)
    coeffs = np.zeros((bands, bands), dtype=np.float32)

    # 第一分量直接作为基
    U[0] = ms_block[0]
    
    for i in range(1, bands):
        proj = np.zeros((h, w), dtype=np.float32)
        for j in range(i):
            # 计算标量系数
            weight = np.sum(ms_block[i] * U[j]) / np.sum(U[j] ** 2)
            coeffs[i, j] = weight
            proj += weight * U[j]
        
        U[i] = ms_block[i] - proj

    return U, coeffs

# -------------------------------------------------
# Inverse Gram–Schmidt 
# -------------------------------------------------
def inverse_gram_schmidt(U, coeffs):
    """
    使用预计算的系数进行逆变换。
    """
    bands, h, w = U.shape
    ms_out = np.zeros_like(U, dtype=np.float32)

    ms_out[0] = U[0]
    
    for i in range(1, bands):
        proj = np.zeros((h, w), dtype=np.float32)
        for j in range(i):
            # 关键：使用传入的固定系数，而不是重新计算
            weight = coeffs[i, j]
            proj += weight * U[j] # 这里的 U[j] 已经是可能被替换过的了(注入了细节)
        
        ms_out[i] = U[i] + proj

    return ms_out

# -------------------------------------------------
# Main GS Pan Sharpening pipeline
# -------------------------------------------------

def gs_pan_sharpen(ms_file, pan_file, out_file, alpha, weights, out_dtype=gdal.GDT_Float32):

    ms_ds = gdal.Open(ms_file)
    pan_ds = gdal.Open(pan_file)

    if ms_ds is None or pan_ds is None:
        raise RuntimeError("Failed to open input images")
    
    # Force pixel coordinate system if georef is missing
    gt = (0, 1, 0, 0, 0, -1)
    ms_ds.SetGeoTransform(gt)
    pan_ds.SetGeoTransform(gt)

    # 1. Resample MS
    print("Resampling MS to PAN resolution...")
    ms = resample_ms_to_pan(ms_ds, pan_ds)
    pan = pan_ds.ReadAsArray().astype(np.float32)

    bands, h, w = ms.shape

    # 2. Simulated PAN'
    if bands >= 3:
        weight_arr = np.array(weights, dtype=np.float32)[:, None, None]
        pan_prime = np.sum(ms[:3] * weight_arr, axis=0)
    else:
        pan_prime = ms[0]

    ms_ext = np.zeros((bands + 1, h, w), dtype=np.float32)
    ms_ext[0] = pan_prime
    ms_ext[1:] = ms

    # 3. GS transform
    print("GS transform...")
    U, coeffs = gram_schmidt(ms_ext)

    # 4. Histogram matching
    pan_matched = ((pan - pan.mean()) * (pan_prime.std() / pan.std())+ pan_prime.mean())
    U[0] = pan_prime + alpha * (pan - pan_prime)

    # 5. Inverse GS
    print("Inverse GS...")
    ms_sharpened_extend = inverse_gram_schmidt(U, coeffs)
    ms_sharpened = ms_sharpened_extend[1:]
    ms_sharpened = np.clip(ms_sharpened, 0, 65535)

    # 6. Save output
    driver = gdal.GetDriverByName("GTiff")
    out_ds = driver.Create(out_file, pan_ds.RasterXSize, pan_ds.RasterYSize, bands, out_dtype )

    for i in range(bands):
        out_ds.GetRasterBand(i + 1).WriteArray(ms_sharpened[i])

    out_ds.FlushCache()
    out_ds = None

    print("MS channel mean:", ms[:3].mean(axis=(1,2)))

    print("GS Pan Sharpening finished:", out_file)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Gram–Schmidt Pan Sharpening"
    )

    parser.add_argument("--ms", required=True, help="Input MS image (GeoTIFF)")
    parser.add_argument("--pan", required=True, help="Input PAN image (GeoTIFF)")
    parser.add_argument("--out", required=True, help="Output sharpened MS image")
    parser.add_argument(
        "--alpha",
        type=float,
        default=1.2,
        help="PAN injection strength (default: 1.2)"
    )
    parser.add_argument(
        "--weights",
        type=float,
        nargs=3,
        default=(0.1, 0.59, 0.31),
        help="Weights for PAN simulation (R G B)"
    )

    args = parser.parse_args()

    ms_ds = gdal.Open(args.ms)
    ms_width = ms_ds.RasterXSize

    gs_pan_sharpen(
        ms_file=args.ms,
        pan_file=args.pan,
        out_file=args.out,
        alpha=args.alpha,
        weights=tuple(args.weights)
    )