// How many tests `dotnet test` has run, and of how many (docs/architecture/analysis-playbook.md, «Report the progress
// of a tool»): a logger of VSTest hears the result of each test and, where they are listed and not run, how many there
// are (github.com/microsoft/vstest, docs/report.md, «Create a test logger»).
//
// VSTest has a process for each target framework and, of a solution, for each project, more of them at a time. So the
// sum is in the file, which one process at a time opens. What a test starts is given neither the file's name nor the
// logger (`Daodan.Progress.targets`).
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Threading;
using Microsoft.VisualStudio.TestPlatform.ObjectModel;
using Microsoft.VisualStudio.TestPlatform.ObjectModel.Client;

namespace Daodan
{
    [FriendlyName("daodan")]
    [ExtensionUri("logger://daodan")]
    public sealed class Progress : ITestLogger
    {
        private readonly HashSet<Guid> ended = new HashSet<Guid>();
        private string file;

        public void Initialize(TestLoggerEvents events, string folder)
        {
            file = Environment.GetEnvironmentVariable("DAODAN_PROGRESS");
            Environment.SetEnvironmentVariable("DAODAN_PROGRESS", null);
            Environment.SetEnvironmentVariable("CustomAfterMicrosoftCommonTargets", null);
            events.DiscoveryComplete += (sender, said) => Add(0, said.TotalCount);
            // Data that the list could not tell apart are more results of one test of the list.
            events.TestResult += (sender, said) => Add(ended.Add(said.Result.TestCase.Id) ? 1 : 0, 0);
        }

        private void Add(long run, long listed)
        {
            for (int tries = 0; file != null && run + listed > 0; tries++)
            {
                try
                {
                    using (FileStream stream = new FileStream(file, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
                    {
                        stream.Seek(-Math.Min(stream.Length, 64), SeekOrigin.End);
                        string[] words = new StreamReader(stream).ReadToEnd().TrimEnd().Split(' ', '\n');
                        long total = listed, done = run;
                        if (words.Length >= 3)
                        {
                            long before;
                            total += long.TryParse(words[words.Length - 1], out before) ? before : 0;
                            done += long.Parse(words[words.Length - 2]);
                        }
                        byte[] line = Encoding.ASCII.GetBytes("tests " + done + " " + (done > total ? "-" : "" + total) + "\n");
                        stream.Write(line, 0, line.Length);
                        return;
                    }
                }
                catch (IOException) when (tries < 100)
                {
                    Thread.Sleep(10);
                }
                catch (Exception)
                {
                    file = null;
                }
            }
        }
    }
}
