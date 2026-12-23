// 笃笃猫御用 · 安装向导（三页导览 + 完成页）
// 第1页 安装选项 → 第2页 使用说明 → 第3页 安装进度 → 第4页 完成
// 猫图风格：米白纸底 + 淡猫水印 + 底部插图带（复用 ui_assets 素材）
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

class WanlonWizard : Form
{
    const int W = 640, H = 472, BAND_H = 104, NAV_Y = 314;
    static string exeDir;
    Image band, wm;
    Control[][] pages;
    Button btnBack, btnNext, btnCancel, btnInstall;
    TextBox txtPath, txtLog;
    RadioButton rbDef, rbCus, rbSimp, rbTrad;
    CheckBox chkLegacy;
    Label lblHead, lblSub, lblDone;
    int page = 0;
    bool busy = false;

    public WanlonWizard()
    {
        Text = "【笃笃猫御用】安装";
        ClientSize = new Size(W, H);
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false; MinimizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(240, 240, 240);
        Font = new Font("Microsoft YaHei UI", 9.5F);
        DoubleBuffered = true;
        band = LoadRes("band_setup.png");
        wm = LoadRes("wm_setup.png");
        BuildUi();
        ApplyPage(0);
    }

    static Image LoadRes(string name)
    {
        Assembly a = Assembly.GetExecutingAssembly();
        using (Stream s = a.GetManifestResourceStream(name))
        {
            if (s == null) return null;
            return Image.FromStream(s);
        }
    }

    protected override void OnPaintBackground(PaintEventArgs e)
    {
        Graphics g = e.Graphics;
        g.Clear(BackColor);
        g.SmoothingMode = SmoothingMode.AntiAlias;
        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
        if (wm != null)
        {
            int iw = (int)(W * 0.42), ih = wm.Height * iw / wm.Width;
            var ia = new ImageAttributes();
            var cm = new ColorMatrix();
            cm.Matrix33 = 0.14f;
            ia.SetColorMatrix(cm);
            g.DrawImage(wm, new Rectangle(W - iw - 8, 46, iw, ih), 0, 0, wm.Width, wm.Height,
                        GraphicsUnit.Pixel, ia);
        }
        if (band != null)
        {
            int bh = band.Height * W / band.Width;   // 按原图比例，别裁掉「Wanlon」那行
            g.DrawImage(band, new Rectangle(0, H - bh, W, bh));
        }
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        using (var pen = new Pen(Color.FromArgb(214, 207, 194)))
            e.Graphics.DrawLine(pen, 20, NAV_Y - 14, W - 20, NAV_Y - 14);
    }

    void BuildUi()
    {
        int x = 26, y = 20;

        lblHead = new Label();
        lblHead.Text = "安装选项";
        lblHead.Font = new Font("Microsoft YaHei UI", 13F, FontStyle.Bold);
        lblHead.ForeColor = Color.FromArgb(107, 85, 57);
        lblHead.BackColor = Color.Transparent;
        lblHead.AutoSize = true;
        lblHead.Location = new Point(x, y);
        Controls.Add(lblHead);

        lblSub = new Label();
        lblSub.Text = "选好后按「下一页」看说明，再按「安装」。";
        lblSub.ForeColor = Color.FromArgb(140, 124, 106);
        lblSub.BackColor = Color.Transparent;
        lblSub.AutoSize = true;
        lblSub.Location = new Point(x + 82, y + 8);
        Controls.Add(lblSub);

        // 第1页：输入语言
        Label l1 = Cap("输入语言", x, 62);
        rbSimp = Radio("中文（简体，中国大陆）", x + 12, 88, true);
        rbTrad = Radio("中文（简体，台湾）", x + 12, 112, false);
        Label l2 = Cap("用户文件夹", x, 146);
        rbDef = Radio("使用默认位置", x + 12, 172, true);
        rbCus = Radio("我来指定位置", x + 170, 172, false);
        txtPath = new TextBox();
        txtPath.Location = new Point(x + 12, 198);
        txtPath.Size = new Size(360, 24);
        txtPath.Enabled = false;
        txtPath.Text = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Rime");
        Controls.Add(txtPath);
        Button brw = new Button();
        brw.Text = "选择";
        brw.Location = new Point(x + 382, 196);
        brw.Size = new Size(74, 28);
        brw.Enabled = false;
        brw.Click += delegate
        {
            using (var f = new FolderBrowserDialog())
            {
                f.Description = "选择 Rime 用户文件夹";
                if (Directory.Exists(txtPath.Text)) f.SelectedPath = txtPath.Text;
                if (f.ShowDialog(this) == DialogResult.OK) txtPath.Text = f.SelectedPath;
            }
        };
        Controls.Add(brw);
        rbCus.CheckedChanged += delegate
        {
            txtPath.Enabled = rbCus.Checked;
            brw.Enabled = rbCus.Checked;
        };
        chkLegacy = new CheckBox();
        chkLegacy.Text = "旧版IME支持";
        chkLegacy.Location = new Point(x + 12, 234);
        chkLegacy.AutoSize = true;
        chkLegacy.BackColor = Color.Transparent;
        Controls.Add(chkLegacy);
        Label l3 = new Label();
        l3.Text = "（仅当某些程序出现问题时启用此项）";
        l3.ForeColor = Color.FromArgb(150, 140, 128);
        l3.BackColor = Color.Transparent;
        l3.AutoSize = true;
        l3.Location = new Point(x + 116, 237);
        Controls.Add(l3);

        // 第2页：使用说明（用户原文节选）
        Label r = new Label();
        r.Text =
            "字母 → 候选 → 数字候选 → 数字标调 → 空格确认。\r\n\r\n" +
            "1. 点【笃笃猫御用】的帝国纹章图标（或按 Win+Space 切过来）。\r\n" +
            "2. 本输入法采用 QWERTY 拉丁字母方案，一个 unit（C+V）一个 unit 地输入。\r\n" +
            "3. 候选框每页共 9 个候选，用按键 1~9 选择；- 和 = 或 PageUp / PageDown 翻页。\r\n" +
            "4. 选完该 unit 后用 1~9 选声调，0 表示不标调（默认 0）。\r\n" +
            "5. 空格确认当前候选，Esc 取消这次输入。\r\n\r\n" +
            "快捷键：Win+空格 切换输入法；Ctrl+` 呼出方案选单；F4 同上。\r\n\r\n" +
            "字体：输入法用 Dudu Wanlon（由等线改制，带连笔和声调避让），装到你的用户字体目录；\r\n" +
            "在 Word、记事本里把字体选成 Dudu Wanlon 就能看到连笔效果。";
        r.Location = new Point(x, 62);
        r.Size = new Size(W - 2 * x - 10, 232);
        r.BackColor = Color.Transparent;
        r.ForeColor = Color.FromArgb(51, 39, 28);
        Controls.Add(r);

        // 第3页：安装进度
        txtLog = new TextBox();
        txtLog.Multiline = true;
        txtLog.ReadOnly = true;
        txtLog.ScrollBars = ScrollBars.Vertical;
        txtLog.Location = new Point(x, 66);
        txtLog.Size = new Size(W - 2 * x - 10, 210);
        txtLog.BackColor = Color.FromArgb(252, 250, 246);
        txtLog.BorderStyle = BorderStyle.FixedSingle;
        Controls.Add(txtLog);

        // 第4页：完成
        lblDone = new Label();
        lblDone.Text = "安装完成 ☺\r\n\r\n笃笃猫御用已就位：字体、方案、笃笃猫皮肤都已部署。\r\n" +
                       "现在按 Win+Space 切到【笃笃猫御用】，把 Word / 记事本的字体设为 Dudu Wanlon 即可。";
        lblDone.Location = new Point(x, 80);
        lblDone.Size = new Size(W - 2 * x - 10, 180);
        lblDone.BackColor = Color.Transparent;
        lblDone.ForeColor = Color.FromArgb(51, 39, 28);
        Controls.Add(lblDone);

        // 导航按钮
        btnCancel = Nav("取消", W - 26 - 88);
        btnCancel.Click += delegate { Close(); };
        btnNext = Nav("下一页", W - 26 - 88 - 8 - 96);
        btnNext.Click += delegate { Next(); };
        btnBack = Nav("上一步", W - 26 - 88 - 8 - 96 - 8 - 96);
        btnBack.Click += delegate { if (page > 0 && !busy) ApplyPage(page - 1); };

        BuildInstallButton();

        pages = new Control[][] {
            new Control[] { lblHead, lblSub, l1, rbSimp, rbTrad, l2, rbDef, rbCus, txtPath, brw, chkLegacy, l3 },
            new Control[] { lblHead, lblSub, r },
            new Control[] { lblHead, lblSub, txtLog },
            new Control[] { lblHead, lblSub, lblDone }
        };
    }

    Label Cap(string t, int x, int y)
    {
        Label l = new Label();
        l.Text = t;
        l.Font = new Font("Microsoft YaHei UI", 10.5F, FontStyle.Bold);
        l.ForeColor = Color.FromArgb(122, 96, 64);
        l.BackColor = Color.Transparent;
        l.AutoSize = true;
        l.Location = new Point(x, y);
        Controls.Add(l);
        return l;
    }

    RadioButton Radio(string t, int x, int y, bool chk)
    {
        RadioButton r = new RadioButton();
        r.Text = t;
        r.AutoSize = true;
        r.Checked = chk;
        r.BackColor = Color.Transparent;
        r.ForeColor = Color.FromArgb(51, 39, 28);
        r.Location = new Point(x, y);
        Controls.Add(r);
        return r;
    }

    Button Nav(string t, int x)
    {
        Button b = new Button();
        b.Text = t;
        b.Size = new Size(96, 30);
        b.Location = new Point(x, NAV_Y);
        b.FlatStyle = FlatStyle.System;
        Controls.Add(b);
        return b;
    }

    void ApplyPage(int p)
    {
        page = p;
        foreach (Control c in Controls)
            if (c != btnBack && c != btnNext && c != btnCancel && c != btnInstall) c.Visible = false;
        foreach (Control c in pages[p]) c.Visible = true;
        btnBack.Visible = p >= 1 && p <= 2;
        btnCancel.Visible = p <= 2;
        btnNext.Visible = p <= 1;
        btnInstall.Visible = p == 2;
        btnInstall.Enabled = !busy;
        if (p == 3) { btnNext.Visible = true; btnNext.Text = "完成"; btnNext.Click -= NextHandler; btnNext.Click += CloseHandler; }
        else { btnNext.Click -= CloseHandler; btnNext.Click -= NextHandler; btnNext.Click += NextHandler; btnNext.Text = "下一页"; }
        string[] heads = { "安装选项", "使用说明", "正在安装", "安装完成" };
        string[] subs = { "选好后按「下一页」看说明，再按「安装」。", "看一遍就能上手。", "别关窗口，很快。", "" };
        lblHead.Text = heads[p];
        lblSub.Text = subs[p];
        Invalidate();
    }

    EventHandler nextH, closeH;
    EventHandler NextHandler { get { if (nextH == null) nextH = delegate { Next(); }; return nextH; } }
    EventHandler CloseHandler { get { if (closeH == null) closeH = delegate { Close(); }; return closeH; } }

    void Next()
    {
        if (busy) return;
        if (page < 2) { ApplyPage(page + 1); return; }
    }

    void BuildInstallButton()
    {
        btnInstall = Nav("安装", W - 26 - 88);
        btnInstall.Click += delegate { RunInstall(); };
    }

    void RunInstall()
    {
        if (busy) return;
        busy = true;
        btnInstall.Enabled = false;
        btnBack.Enabled = false;
        btnCancel.Enabled = false;
        txtLog.Clear();
        string ps1 = Path.Combine(exeDir, "install.ps1");
        if (!File.Exists(ps1))
        {
            Log("[!] 找不到 install.ps1（应与本程序同目录）");
            busy = false; btnInstall.Enabled = true; btnBack.Enabled = true; btnCancel.Enabled = true;
            return;
        }
        Log("安装开始……");
        ProcessStartInfo psi = new ProcessStartInfo();
        psi.FileName = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows),
                                    @"System32\WindowsPowerShell\v1.0\powershell.exe");
        psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File \"" + ps1 + "\"";
        psi.WorkingDirectory = exeDir;
        psi.UseShellExecute = false;
        psi.RedirectStandardOutput = true;
        psi.RedirectStandardError = true;
        psi.CreateNoWindow = true;
        Process p = new Process();
        p.StartInfo = psi;
        p.OutputDataReceived += delegate (object s, DataReceivedEventArgs e) { if (e.Data != null) Log(e.Data); };
        p.ErrorDataReceived += delegate (object s, DataReceivedEventArgs e) { if (e.Data != null) Log(e.Data); };
        p.Start();
        p.BeginOutputReadLine();
        p.BeginErrorReadLine();
        p.EnableRaisingEvents = true;
        p.Exited += delegate
        {
            try
            {
                BeginInvoke((Action)delegate
                {
                    Log("安装器退出码：" + p.ExitCode);
                    busy = false;
                    // 最后尝试启动服务/部署器
                    TryStartService();
                    ApplyPage(3);
                    btnBack.Visible = false; btnCancel.Visible = false;
                });
            }
            catch { }
        };
    }

    void TryStartService()
    {
        try
        {
            string[] c = { @"C:\Program Files\Rime\weasel-0.17.4\DuDuCatDeployer.exe",
                           @"C:\Program Files (x86)\Rime\weasel-0.17.4\DuDuCatDeployer.exe" };
            foreach (string f in c)
                if (File.Exists(f)) { Process.Start(f, "/deploy"); Log("→ 已调用部署器重新部署"); return; }
        }
        catch { }
    }

    void Log(string s)
    {
        if (InvokeRequired) { BeginInvoke((Action)delegate { Log(s); }); return; }
        txtLog.AppendText(s + "\r\n");
    }

    [STAThread]
    static void Main(string[] args)
    {
        exeDir = Path.GetDirectoryName(Application.ExecutablePath);
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);

        if (args.Length >= 2 && args[0] == "--snapshot")
        {
            string outDir = args[1];
            Directory.CreateDirectory(outDir);
            var f = new WanlonWizard();
            f.StartPosition = FormStartPosition.Manual;
            f.Location = new Point(-6000, -6000);
            f.ShowInTaskbar = false;
            f.Show();
            Application.DoEvents();
            for (int i = 0; i <= 3; i++)
            {
                f.ApplyPage(i);
                Application.DoEvents();
                using (var bmp = new Bitmap(f.ClientSize.Width, f.ClientSize.Height))
                {
                    f.DrawToBitmap(bmp, new Rectangle(0, 0, bmp.Width, bmp.Height));
                    bmp.Save(Path.Combine(outDir, string.Format("page{0}.png", i + 1)), ImageFormat.Png);
                }
            }
            f.Close();
            return;
        }

        Application.Run(new WanlonWizard());
    }
}

