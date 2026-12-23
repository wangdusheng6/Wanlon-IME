using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

class WanlonSetup
{
    static readonly string[] Names = new string[] {
        "WanlonSetup.exe",
        "dudu_wanlon.ttf","wanlon_p15.ttf","wanlon.schema.yaml","wanlon.dict.yaml","duducat.custom.yaml",
        "wanlon_common.lua","wanlon_proc.lua","wanlon_trans.lua","install.ps1"
    };

    static string PickWorkDir()
    {
        string[] cands = new string[] {
            Path.Combine(Path.GetTempPath(), "WanlonSetup"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "WanlonSetup"),
            Path.Combine(Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location), "WanlonSetup_tmp")
        };
        foreach (string c in cands)
        {
            try { Directory.CreateDirectory(c); File.WriteAllText(Path.Combine(c, ".w"), "x"); File.Delete(Path.Combine(c, ".w")); return c; }
            catch { }
        }
        return null;
    }

    [STAThread]
    static void Main()
    {
        string tmp = PickWorkDir();
        if (tmp == null)
        {
            MessageBox.Show("没有可写的临时目录，安装无法继续。", "笃笃猫御用", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }
        string dir = Path.Combine(tmp, "files_" + Guid.NewGuid().ToString("N").Substring(0, 6));
        try
        {
            Directory.CreateDirectory(dir);
            Assembly asm = Assembly.GetExecutingAssembly();
            foreach (string n in Names)
            {
                Stream s = asm.GetManifestResourceStream(n);
                if (s == null) continue;
                using (s) using (FileStream fs = File.Create(Path.Combine(dir, n))) { s.CopyTo(fs); }
            }

            // 交给向导窗口：安装选项 → 使用说明 → 安装进度 → 完成
            ProcessStartInfo psi = new ProcessStartInfo();
            psi.FileName = Path.Combine(dir, "WanlonSetup.exe");
            psi.WorkingDirectory = dir;
            psi.UseShellExecute = false;
            Process p = Process.Start(psi);
            p.WaitForExit();
        }
        catch (Exception ex)
        {
            MessageBox.Show("安装器出错：" + ex.GetType().Name + " - " + ex.Message, "笃笃猫御用",
                            MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally
        {
            try { Directory.Delete(dir, true); } catch { }
        }
    }
}
