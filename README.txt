【笃笃猫御用】输入法使用说明
================================

是文档为笃笃猫御用（Wanlon）输入法用法之说明。
笃笃猫陛下御用Wanlon-lesa之Windows端适配输入法。
兹锡与黔民。

一、开始打字
----------------

1. 点击切换到【笃笃猫御用】的帝国纹章图标（或按 Win+Space 切过来），状态栏之图标为Wanlon语言与文化之神圣象征。
2. 本输入法采用QWERTY拉丁字母的方案，映射对应见第二节。
3. 万综字母采用采用一个辅音（C）一个元音（V）为一个基本单元（unit）的书写方式。故本输入法采用一个unit一个unit输入的方式。
4. 候选框里会列出这一串字母能拼出的候选词，候选词为CV格式的unit。每页共9个候选词，用按键 1~9 选择候选词。默认（default）为第一个候选词。
5. 选完该CV unit以后，用按键 1~9 以及 0 选择声调， 0 表示不标调。默认（default）为 0 ，即不标声调。
5. 继续下一个CV unit的输入。注意这个和是否空格无关。

字母 → 候选 → 数字候选 → 数字标调 → 空格确认。


二、QWERTY拉丁字母与万综字母的映射
-------------------------------

（一）元音（音节核）36 个
  键      字母         音值
  a       alef       /a,ə,e/
  an      an         /an,en/
  ang     awnt       /bn,əg/
  ao      aw         /æo,əʊ/
  e       et         /e,æ/
  ei      eih        /ei/
  en      eyin       /en,ən/
  eng     ewl        /əŋ/
  eo      epasel     /ə/
  i       yod        /j,i/
  ia      ial        /iə,ə/
  ian     yan        /Ian/
  iang    yawnt      /Ibn,əbn,iəg/
  iao     yaw        /iæo/
  ie      ieh        /iə,e,i/
  in      ayin       /In/
  ing     yel        /ɪŋ/
  iong    yol        /ioŋ/
  iou     you        /ioʊ/
  o       omecel     /o/
  ong     ol         /oŋ/
  ou      ou         /ou/
  r       ra         /r/
  u       upasel     /u,w/
  ua      ual        /uə,ʊ/
  uan     uan        /uon/
  uang    uawnt      /uæŋ/
  ue      uet        /uə,uæ/
  uei     ueih       /uei/
  un      uayin      /un/
  ung     uel        /uŋ/
  uo      omagal     /uɒ/
  y       iupasel    /iʊ,ɨ/
  yan     iuan       /iuon/
  ye      yed        /iʊe/
  yun     yayin      /IuIv/

（二）辅音 32 个
  键    字母         音值
  b     bet        /b/
  c     tsad       /ts/
  ch    chayin     /tʃ/
  d     dalet      /d/
  dh    thou       /θ/
  dr    drol       /dʒ,i/
  dz    zur        /z,i/
  f     fesh       /f/
  g     gimeal     /g,ʒ/
  h     he         /h/
  j     jim        /ʒ,j,h/
  k     qu'ap      /ɣ/
  l     lamed      /l/
  l     lesh       /ɛ,i/
  m     mul        /m/
  n     nal        /n/
  p     pel        /p/
  q     qof        /r,ʁ,q/
  qw    qu'uiac    /ɣw,i/
  r     rol        /r/
  rr    resh       /ɾ/
  s     siecam     /s/
  sh    shin       /ʃ/
  t     taw        /t/
  th    thet       /θ,ð,i/
  tr    trol       /tʃ,i/
  v     val        /v/
  w     wal        /w/
  x     xin        /x/
  y.    yid        /j,i/
  z     zayin      /dʒ/
  zh    zhad       /dʒ/

（三）注
- 键 r 会同时给出多个候选：ra / rol
- 键 l 会同时给出多个候选：lamed / lesh
- 带句点的 y. 即 yid，句点须一并敲出。


三、候选和排序
--------------

- 候选词为CV格式的unit。每页共9个候选，用按键 1~9 选择候选词，同时可以用 - 和 = 或者 PageUp / PageDown 翻页。
- 输入法会记住选过的unit，并且每选一次都会把优先级+5，以确保用户体验。但是注意，该项数据仅存于用户本地，并不做任何数据收集与商业化之使用。


四、快捷键
----------

  Win + 空格         切换输入法
  Ctrl + `          呼出方案选单（尽管只有wanlon一个方案）
  F4                同上
  空格               确认当前候选
  Esc               取消这次输入


五、字形和字体
--------------

- 输入法用的字体是Dudu Wanlon（由等线改制，带连笔和声调避让）。
- 安装包会把它装到用户电脑的用户字体目录内，在Word、记事本里选中 Dudu Wanlon就能看到连笔效果。
- 如果某个软件里看到方块（Tofu）或者不连笔，检查：（1）字体是不是Dudu Wanlon；（2）有没有把这个软件的默认字体改成Dudu Wanlon。
- 可使用typing.html网页进行输入demo。字体与是网页之效果同等。


六、本输入法会修改的配置
---------------------

用户目录：%AppData%\Rime

  wanlon.schema.yaml     方案本体（候选页数、开关、候选框样式）
  wanlon.dict.yaml       词库
  duducat.custom.yaml    字体、配色、候选窗排版
  default.custom.yaml    方案列表（仅wanlon）
  build\                 部署后生成的二进制缓存


七、报告问题
--------------

- 打字无响应：先看右下角图标在不在，再检查状态栏是不是wanlon。
- 候选窗不出现：重新部署多一次；还不行就注销再登录。
- 字体显示成方块：确认字体已安装（设置→个性化→字体里搜索Dudu Wanlon）。
- 服务没起来：开始菜单里有【笃笃猫御用】算法服务，请点击。
- 有更多问题，可以MailTo：wangdusheng6@gmail.com，联系陛下进行改进。


八、关于本输入法
--------------------

内核基于开源输入法引擎（librime/Weasel，遵循GPLv3），
字形、方案、词库与是套说明书皆是笃笃猫大帝之御笔。
