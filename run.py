import argparse
import os

def run_cmd(cmd):
    print("\nRunning:", cmd)
    ret = os.system(cmd)
    if ret != 0:
        raise RuntimeError("Command failed")

def pipeline_rgb(args):

    print("==== Pipeline: R G B -> PAN ====")
    rgb_aligned = "result/RGB_aligned.tif"
    registered = "result/MS_registered.tif"

    # Step1 SIFT_RGB
    cmd1 = (
        f"python SIFT_RGB.py "
        f"--R {args.R} "
        f"--G {args.G} "
        f"--B {args.B} "
        f"--out {rgb_aligned}"
    )
    run_cmd(cmd1)

    # Step2 SIFT
    cmd2 = (
        f"python SIFT.py "
        f"--pan {args.pan} "
        f"--ms {rgb_aligned} "
        f"--out {registered}"
    )
    run_cmd(cmd2)

    # Step3 GS
    cmd3 = (
        f"python GS_Pansharpening.py "
        f"--ms {registered} "
        f"--pan {args.pan} "
        f"--out {args.out}"
    )
    run_cmd(cmd3)


def pipeline_ms(args):

    print("==== Pipeline: MS -> PAN ====")
    registered = "MS_registered.tif"

    # Step2 SIFT
    cmd2 = (
        f"python SIFT.py "
        f"--pan {args.pan} "
        f"--ms {args.ms} "
        f"--out {registered}"
    )
    run_cmd(cmd2)

    # Step3 GS
    cmd3 = (
        f"python GS_Pansharpening.py "
        f"--ms {registered} "
        f"--pan {args.pan} "
        f"--out {args.out}"
    )
    run_cmd(cmd3)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Full Remote Sensing Pipeline")

    # RGB模式
    parser.add_argument("--R", help="R band")
    parser.add_argument("--G", help="G band")
    parser.add_argument("--B", help="B band")

    # MS模式
    parser.add_argument("--ms", help="MS image")

    # 公共参数
    parser.add_argument("--pan", required=True, help="PAN image")
    parser.add_argument("--out", default="result/MS_sharpened.tif")

    args = parser.parse_args()

    # 自动判断流程
    if args.R and args.G and args.B:
        pipeline_rgb(args)

    elif args.ms:
        pipeline_ms(args)

    else:
        raise ValueError(
            "You must provide either:\n"
            "--R --G --B  OR  --ms"
        )