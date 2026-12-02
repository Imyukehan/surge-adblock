# 国内常用网站与 App 去广告

适用于 Surge iOS 和 macOS 的模块合集。各模块在 Surge 的「去广告」分类下按需安装和启用。

## 模块目录

| 类别 | 模块 |
| --- | --- |
| 基础和兼容 | [通用去广告](modules/General.sgmodule) · [阿里系兼容](modules/Alibaba-Compatibility.sgmodule) · [Maipo 兼容](modules/Maipo-Compatibility.sgmodule) |
| 内容社区 | [哔哩哔哩](modules/Bilibili.sgmodule) · [微博](modules/Weibo.sgmodule) · [知乎](modules/Zhihu.sgmodule) · [百度贴吧](modules/Tieba.sgmodule) · [小红书](modules/Xiaohongshu.sgmodule) · [酷安](modules/Coolapk.sgmodule) · [LOFTER](modules/Lofter.sgmodule) · [Pixiv](modules/Pixiv.sgmodule) · [大师兄影视](modules/Dashixiong.sgmodule) · [网易云音乐](modules/NetEaseMusic.sgmodule) |
| 购物和生活 | [淘宝](modules/Taobao.sgmodule) · [闲鱼](modules/Goofish.sgmodule) · [菜鸟](modules/Cainiao.sgmodule) · [盒马](modules/Freshippo.sgmodule) · [天猫](modules/Tmall.sgmodule) · [天猫精灵](modules/TmallGenie.sgmodule) · [阿里巴巴](modules/Alibaba1688.sgmodule) · [大麦](modules/Damai.sgmodule) · [淘票票](modules/Taopiaopiao.sgmodule) · [考拉海购](modules/Kaola.sgmodule) · [一淘](modules/ETao.sgmodule) · [喵街](modules/Miaojie.sgmodule) · [京东](modules/JD.sgmodule) · [美团](modules/Meituan.sgmodule) · [拼多多](modules/Pinduoduo.sgmodule) · [什么值得买](modules/SMZDM.sgmodule) · [小米商城](modules/XiaomiShop.sgmodule) · [猫眼](modules/Maoyan.sgmodule) · [贝壳找房](modules/Beike.sgmodule) · [58 同城](modules/58.sgmodule) |
| 出行和工具 | [高德地图](modules/Amap.sgmodule) · [飞猪](modules/Fliggy.sgmodule) · [滴滴出行](modules/Didi.sgmodule) · [携程](modules/Ctrip.sgmodule) · [铁路 12306](modules/Railway12306.sgmodule) · [百度网盘](modules/BaiduNetdisk.sgmodule) · [夸克](modules/Quark.sgmodule) · [UC 浏览器](modules/UC.sgmodule) · [米游社](modules/Miyoushe.sgmodule) · [脉脉](modules/Maimai.sgmodule) · [我的南京](modules/Nanjing.sgmodule) · [招商银行](modules/CMB.sgmodule) · [中国建设银行](modules/CCB.sgmodule) |

打开对应文件，复制 GitHub 的 `Raw` 链接，在 Surge「模块 → 从 URL 安装模块」中粘贴。使用本地文件时，从合集的 `modules` 目录选取需要的 `.sgmodule`，放到当前 Surge 配置文件所在目录，再到 Surge 的本地模块中启用。

Mac 和 iPhone 可以使用同一文件，模块的开关在每台设备单独设置。使用 HTTPS 重写的 App 模块需要启用 HTTP 重写、脚本和 MITM，并在处理请求的设备上正确安装、信任 Surge 证书。通过 Mac 网关接管的设备也需要信任该 Mac 的 Surge 证书。B 站、闲鱼和天猫精灵的 JQ 重写需要 Surge iOS 5.14.0 或 Mac 5.9.0 及以上。

## 迁移旧合包

- 在旧合包仍可用的情况下先准备所需子模块，再关闭 [旧合包](Domestic-Adblock.sgmodule) 和原版 Ultra，最后启用子模块。需要回退时先关子模块，再启用旧合包。
- 现有配置已引用 ACL4SSR 的 `BanAD.list` 和 `BanProgramAD.list` 时，可以沿用原规则并跳过「通用去广告」。若迁到通用模块，先把模块的两项策略参数填为原策略组名，再移除配置中重复的规则。默认两项用 `REJECT`，模块内含 Mac 的 VPhone 广告放行。模块规则会排在配置规则前，迁移时检查现有的放行顺序。
- 「阿里系兼容」集中处理 AMDC 调度及共用的广告素材。旧合包用户需要保留这部分行为时，可一起启用。菜鸟首页净化随「菜鸟」模块管理。「Maipo 兼容」仅在 Mac 启用，已有同名本地模块可继续沿用。
- 哔哩哔哩模块通过 JQ 保留开屏条目和 ID，停用展示及预下载，并覆盖 `/x/v2/index/splash`。首页和 HTTP/2 视频页仍使用 Biliverse。

## 上游更新

「通用去广告」直接引用 ACL4SSR 的两份规则集。App 模块的 18 项远程脚本直接使用原作者的维护分支、Gist、Worker 或 Biliverse 最新正式版下载地址。Surge 默认每 24 小时重新下载这些外部资源。各 App 匹配哪些接口、使用哪些功能参数由本仓库维护，模块文件更新后需在 Surge 更新模块或替换本地模块文件。

`sources.json` 的 `collection` 记录合集使用的上游地址。旧合包的脚本固定版本和 SHA256 保留在原有记录中，供回退和对照。模块按现有规则拆分，覆盖的是列出的广告接口。App 改接口和已缓存的开屏素材会影响实际效果。

## 检查

```bash
python3 tests/validate.py
python3 tests/test_bili_splash.py
python3 tests/test_goofish.py
curl -fsSL https://github.com/Biliverse/ADBlock/releases/latest/download/response.bundle.js -o /tmp/bili-response.bundle.js
node tests/test_bili_pause.cjs /tmp/bili-response.bundle.js
```

在装有 Surge 的 Mac 上，检查包括每个模块单独使用及合集一起使用的配置语法。B 站开屏测试需要 `jq`，视频页和暂停测试使用当前上游正式版。

## 来源


- [Ultra 规则集合](https://yfamilys.com/module/adultra.sgmodule)
- [Biliverse ADBlock](https://github.com/Biliverse/ADBlock)
- B 站开屏时序参考 [Sparkle](https://github.com/kokoryh/Sparkle/blob/master/src/script/bilibili/json/handler.ts) 和 [May-3](https://github.com/May-3/adblock-rules/blob/main/scripts/bilibili-splash.js)
- 微博广告域名及闲鱼补漏参考 [墨鱼微博规则](https://github.com/ddgksf2013/Rewrite/blob/master/AdBlock/WeiboAds.conf) 和 [墨鱼闲鱼规则](https://github.com/ddgksf2013/Rewrite/blob/master/AdBlock/GoofishAds.conf)
- [ddgksf2013 Scripts](https://github.com/ddgksf2013/Scripts)
- [app2smile rules](https://github.com/app2smile/rules)
- [blackmatrix7](https://github.com/blackmatrix7/ios_rule_script)
- [deezertidal Surge Module](https://github.com/deezertidal/Surge_Module)

上游作品保留原作者权利及各自许可。本仓库没有对第三方脚本授予额外许可。


## 更新记录

- 2026.12.02.1 将旧合包拆为 43 个 App 模块、1 个通用模块及 2 个兼容模块。合集脚本和通用规则由 Surge 定期读取上游。B 站更新开屏处理，微博补广告策略域名，闲鱼补两类开屏请求并移除商品推荐中的明确广告卡。

### 旧合包

- 2026.10.21.1：B站依赖升级到 Biliverse 0.7.5，保留自定义开屏 `list` / `keep_ids` 清空补丁，补接普通视频页、异步推荐、播放器提示及结束页广告过滤；其他 App 规则不变。

- 2026.10.12.2：按 2026-10-10 Ultra 快照恢复淘宝、盒马、闲鱼、菜鸟、飞猪等阿里系接口、MITM 主机名、AMDC 调度脚本及菜鸟处理。AMDC/菜鸟脚本固定到同一已审查版本；广告本地响应恢复为原来的两个空格。全局 HTTP/2 解密继续为 B站暂停接口启用，登录及支付改善效果等待用户观察。

- 2026.10.12.1：开屏补丁同时清空 `data.keep_ids`。实测发现 `list` 已清空时，响应仍携带多个保留 ID；补齐这一遗漏，客户端持续开屏广告的改善效果仍需验证。

- 2026.10.11.2：接入 Biliverse 原版 `PlayPause` 暂停广告处理，仅匹配暂停接口，不扩展到其他播放或评论接口。

- 2026.10.11.1：补充清空 B 站开屏响应的 `data.list`，修复 Biliverse 0.7.3 只处理其他开屏字段的遗漏。保持原有首页过滤方式。此修改不能直接删除 App 已保存到本机的广告素材，隔夜首次启动效果仍需实测。
