# 主页素材

README.md 通过 picture 和 prefers-color-scheme 选择横幅与项目卡片。浅色使用 day.png，深色使用 night-sky.png。默认回退到浅色。

.github/workflows/headers.yml 每小时从 assets/headers 按 day 和 night 前缀分别随机抽取一张 PNG，更新 profile-banners 分支。随机结果可能与上轮相同。

- assets/aervox.svg、assets/zenv.svg、assets/ascend.svg 和 assets/club.svg 是浅色卡片，对应的 -dark.svg 用于深色。图标内嵌在卡片中。
- assets/stack-*.svg 按技术领域分组。彩色图标来自 [Devicon](https://github.com/devicons/devicon)，授权见 [MIT 许可](assets/DEVICON-LICENSE.txt)。深色版文件名带 -dark 后缀。更新卡片时请同步修改替代文字。
- assets/typing.svg 和 assets/typing-dark.svg 包含顶部两句循环字幕，使用系统字体。
