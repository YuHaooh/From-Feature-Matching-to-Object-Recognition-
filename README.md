<<<<<<< HEAD
# workflow



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

- [ ] [Create](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file) or [upload](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#upload-a-file) files
- [ ] [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin http://120.46.142.77:8890/remotesensingpreprocessing/workflow.git
git branch -M main
git push -uf origin main
```

## Integrate with your tools

- [ ] [Set up project integrations](http://192.168.20.32:8929/remotesensingpreprocessing/workflow/-/settings/integrations)

## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
=======
# Remote Sensing Image Registration and Pan-Sharpening Pipeline

This project implements a **high-resolution remote sensing image processing pipeline** including:

1. **RGB channel alignment using SIFT**
2. **Multispectral (MS) to Panchromatic (PAN) registration**
3. **Gram–Schmidt (GS) Pan-sharpening fusion**

The pipeline supports two input modes:

- **RGB mode**: input three single-band images (R, G, B)
- **MS mode**: input a multispectral image directly

The system will automatically select the appropriate processing pipeline.

---

# Pipeline Overview

## Mode 1: RGB Input

Input:

```text
R.tif
G.tif
B.tif
PAN.tif
```
Pipeline:

```text
R G B
↓
SIFT_RGB (channel alignment)
↓
RGB_aligned.tif
↓
SIFT (MS → PAN registration)
↓
MS_registered.tif
↓
GS Pan-sharpening
↓
Final Sharpened Image
```
---

## Mode 2: MS Input

Input:

```text
MS.tif
PAN.tif
```

Pipeline:

```text
MS
↓
SIFT (MS → PAN registration)
↓
MS_registered.tif
↓
GS Pan-sharpening
↓
Final Sharpened Image
```
---

# Project Structure

```text
project/
│
├── img                 # Input
├── result_img          # Output
│
├── run.py              # Main pipeline entry
│
├── SIFT_RGB.py         # RGB channel alignment
├── SIFT.py             # MS → PAN registration
├── GS_Pansharpening.py # GS pan-sharpening fusion
│
├── requirements.txt    # Python dependencies
├── README.md
│
└── data/               # Example data
```
---

# Dependencies

Main libraries used:

```text
OpenCV (SIFT feature extraction)
NumPy
GDAL (GeoTIFF processing)
Scikit-learn
Onnxruntime
```
---

# Usage
## 1. RGB Mode (R G B input)

```bash
python run.py \
--R img/R.tif \
--G img/G.tif \
--B img/B.tif \
--pan img/PAN.tif \
--out result_img/MS_sharpened.tif
```
---

## 2. MS Mode (Multispectral input)

```bash
python run.py \
--ms img/MS.tif \
--pan img/PAN.tif \
--out result_img/MS_sharpened.tif
```
---

# Parameters
| Argument | Description |
|--------|-------------|
| `--R` | Red channel image |
| `--G` | Green channel image |
| `--B` | Blue channel image |
| `--ms` | Multispectral image |
| `--pan` | Panchromatic image |
| `--out` | Output pan-sharpened image |

---

# Methods
## 1. SIFT_RGB.py

```text
1. 读取参考通道和待配准通道的灰度图像。
2. 使用 SIFT 检测关键点并计算描述子。
3. 使用 FLANN 进行特征匹配，并用 Lowe 比值筛选剔除不良匹配。
4. 计算 单应性矩阵 H 并使用 RANSAC 去除异常点。
5. 对待配准通道执行透视变换（warpPerspective）得到对齐图像。
6. 计算评价指标：NCC（归一化互相关）和 RMSE（重投影误差）。
7. 将对齐后的 R、G 通道与参考 B 通道组合成 RGB 图像，并对未对齐区域置黑。
8. 保存结果为 RGB_aligned_black.tif。
```
---

## 2. SIFT.py

```text
1. 图像读取与灰度化：读取 PAN 和 MS 图像，将其归一化为 uint8 并转为灰度图。
2. MS 放大到 PAN 尺寸：使用 cv2.resize 将 MS 图像和灰度图放大到 PAN 的分辨率。
3. 分块处理：按宽度 tile_w=4096 将 PAN 图像分块，对应地裁切 MS 图像。
4. 对每个块进行 SIFT 特征匹配（sift_match），计算单应性矩阵 H。
5. 如果匹配成功，将对应 MS 块做透视变换（warpPerspective）对齐到 PAN 块。
6. 结果合成：将每个对齐后的块拼接到最终结果图像。
7. 保存输出：将对齐后的整幅 MS 图像保存为 registered4.tif。
```
---

## 3. GS_Pansharpening.py

```text
1. 读取与重采样 MS 图像：使用 gdal.Warp 将 MS 图像重采样到 PAN 的分辨率。
2. 模拟 PAN'：根据 MS 前三波段和权重计算模拟全色图（Pan_prime）。
3. ram–Schmidt 正交化：将 MS 块进行 GS 正交化，得到正交基 U 和投影系数 coeffs。
4. 直方图匹配与 PAN 注入：调整 PAN 与 Pan_prime 的统计特性，并按 α 参数注入 PAN 高分辨率细节。
5. 逆 GS 变换：使用预计算系数将高分辨率细节注入正交基，恢复增强后的 MS 图像。
6. 保存结果：使用 GDAL 将最终的高分辨率 MS 图像保存为 GeoTIFF。
```
>>>>>>> f674410 (image fusion)
