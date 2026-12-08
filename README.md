# 国内常用网站与 App 去广告

适用于 Surge iOS 和 macOS。一个模块包含 B 站、微博、淘宝、闲鱼、菜鸟、盒马、高德、知乎等国内常用 App 和网站的广告规则。

## 安装和更新

在 Surge「模块 → 从 URL 安装模块」中输入：

```text
https://raw.githubusercontent.com/Imyukehan/surge-adblock/main/Domestic-Adblock.sgmodule
```

已安装同一地址的用户可以在 Surge 更新模块。启用前请关闭此前拆分的 App 模块或 Ultra，避免规则重复。

需要启用 Surge 的 HTTP 重写、脚本和 MITM，并在接入的设备上安装并信任 Surge 证书。B 站、闲鱼和天猫精灵的 JQ 重写需要 Surge iOS 5.14.0 或 Mac 5.9.0 及以上。Mac 和 iPhone 可用同一链接，各设备的启用状态单独管理。

Mac 上使用 Maipo 时，可单独启用 [Maipo 兼容](modules/Maipo-Compatibility.sgmodule)，排除 `api.weibo.com` 的 HTTPS 解密。

## 规则范围

- B 站通过 JQ 保留开屏条目和 ID，停用展示及预下载，覆盖 `/x/v2/index/splash`。首页和 HTTP/2 视频页继续使用 Biliverse。
- 微博拦广告策略域名及开屏、信息流和详情页推广。闲鱼覆盖两个开屏主机，并从商品推荐中过滤明确标记的广告卡。
- 阿里系含 AMDC 调度处理和菜鸟首页净化。通用广告域名清单由 Surge 配置自行管理。
- Surge 定期下载 `sources.json` 里列出的 18 项上游脚本。接口匹配和功能参数随本模块文件更新。

## 检查

```bash
python3 tests/validate.py
python3 tests/test_bili_splash.py
python3 tests/test_goofish.py
curl -fsSL https://github.com/Biliverse/ADBlock/releases/latest/download/response.bundle.js -o /tmp/bili-response.bundle.js
node tests/test_bili_pause.cjs /tmp/bili-response.bundle.js
```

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

- 2026.12.08.1 去广告合回原订阅地址，包含 B 站、微博和闲鱼的更新。Maipo 兼容为独立模块。

- 2026.12.02.1 将旧合包拆为 43 个 App 模块、1 个通用模块及 2 个兼容模块。合集脚本和通用规则由 Surge 定期读取上游。B 站更新开屏处理，微博补广告策略域名，闲鱼补两类开屏请求并移除商品推荐中的明确广告卡。

### 旧合包

- 2026.10.21.1：B站依赖升级到 Biliverse 0.7.5，保留自定义开屏 `list` / `keep_ids` 清空补丁，补接普通视频页、异步推荐、播放器提示及结束页广告过滤；其他 App 规则不变。

- 2026.10.12.2：按 2026-10-10 Ultra 快照恢复淘宝、盒马、闲鱼、菜鸟、飞猪等阿里系接口、MITM 主机名、AMDC 调度脚本及菜鸟处理。AMDC/菜鸟脚本固定到同一已审查版本；广告本地响应恢复为原来的两个空格。全局 HTTP/2 解密继续为 B站暂停接口启用，登录及支付改善效果等待用户观察。

- 2026.10.12.1：开屏补丁同时清空 `data.keep_ids`。实测发现 `list` 已清空时，响应仍携带多个保留 ID；补齐这一遗漏，客户端持续开屏广告的改善效果仍需验证。

- 2026.10.11.2：接入 Biliverse 原版 `PlayPause` 暂停广告处理，仅匹配暂停接口，不扩展到其他播放或评论接口。

- 2026.10.11.1：补充清空 B 站开屏响应的 `data.list`，修复 Biliverse 0.7.3 只处理其他开屏字段的遗漏。保持原有首页过滤方式。此修改不能直接删除 App 已保存到本机的广告素材，隔夜首次启动效果仍需实测。
