# 数据源和备用入口

## 全网总热点

| 榜单 | 取数方式 |
| --- | --- |
| [抖音热点榜](https://www.iesdouyin.com/share/billboard/) | 公开榜，记录平台更新时间，条目通往站内搜索 |
| [百度热搜](https://top.baidu.com/board?tab=realtime) | 公开榜，保留榜期、原排名和热度，跳过置顶宣传位 |
| [今日头条热榜](https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc) | 公开数据，条目通往头条热点页 |
| [B 站热搜](https://api.bilibili.com/x/web-interface/search/square?limit=25) | 公开数据，条目通往站内搜索 |
| 微博热搜 | [okdata 定时快照](https://okdata.online/zh/tools/hot-search/weibo/) · [微博榜单](https://s.weibo.com/top/summary) |
| 知乎热榜 | [okdata 定时快照](https://okdata.online/zh/tools/hot-search/zhihu/) · [知乎榜单](https://www.zhihu.com/hot) |

以最近成功读取的榜单为依据。带原始时间且超过六小时的快照在单榜标「旧快照」。来源未公开榜期时，只显示本轮读取时间。单榜链接可能指向站内检索或热点聚合页，需要核实事实时再查原报道或原帖。微博和知乎使用第三方快照，保留其采集时间。

## 音乐

- **抖音双榜。** 星愿通常在北京时间 09:40、21:40 更新。官网失败时查同源镜像。 [热歌](https://xingyuan.beer/board/douyin/douyin-music-hot) · [飙升](https://xingyuan.beer/board/douyin/douyin-music-rise) · [采集说明](https://xingyuan.beer/data) · [镜像](https://github.com/gezhongjian/xingyuan-charts-data)
- **辅助榜。** 汽水通过星愿快照读取。QQ 抖音热歌榜和新歌榜均走官网公开前段。网易云三榜各取前 100。 [汽水热歌](https://xingyuan.beer/board/qishui/qishui-hot) · [汽水新歌](https://xingyuan.beer/board/qishui/qishui-new) · [QQ 抖音热歌](https://y.qq.com/n/ryqq_v2/toplist/60) · [QQ 新歌](https://y.qq.com/n/ryqq_v2/toplist/27) · 网易云[热歌](https://music.163.com/discover/toplist?id=3778678)／[新歌](https://music.163.com/discover/toplist?id=3779629)／[飙升](https://music.163.com/discover/toplist?id=19723756)
- **找试听。** 优先汽水，再查 QQ、网易云等平台。抖音原声页打不开时保留榜单链接。GD 仅作个人备用，接口曾拒绝访问。Embeat 用于找相似配乐。 [GD 站方指南](https://www.bilibili.com/opus/998560809508405289) · [Embeat](https://github.com/gdstudio-org/Embeat/blob/main/README_zh.md)

## 热梗和话题

- 梗 Book 订阅打不开时抽查首页。《断网补全计划》从作者合集取盘点。 [梗 Book 订阅](https://www.gengbook.com/feed.php) · [梗 Book 首页](https://www.gengbook.com/) · [断网补全计划](https://space.bilibili.com/646732586/lists/1737772?type=season)
- 找当下玩法用抖音热榜与挑战榜，查最早何时上榜看归档，查梗解释看词典。 [抖音热点榜](https://www.iesdouyin.com/share/billboard/) · [抖音挑战榜](https://xingyuan.beer/board/douyin/douyin-challenge) · [公开归档](https://github.com/solarhell/hot-search-crawler) · [中文梗 Wiki](https://cnmeme.wiki/developers/api/reference)
- 娱乐和音乐事件可从全网总热点的微博、知乎及百度找线索，再核对原帖与音乐创作的关联。 [百度文娱榜](https://top.baidu.com/board?tab=new_entertainment)

## 视频

- 从抖音原声页、歌名加「弹唱／清唱／指弹／合奏」和已核创作者找视频。低粉榜可补找候选。 [抖音低粉榜](https://okdata.online/zh/tools/hot-search/douyin/videos-low-fan/)
- 小红书按题材查原帖。飞瓜 B 站音乐日榜可补新作品与单日新增播放。 [飞瓜 B 站](https://bz.feigua.cn/)
