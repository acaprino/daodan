using System;
using System.Data.Common;
using System.Linq;
using System.Text.Json;
using Microsoft.Extensions.Configuration;

var settings = new ConfigurationBuilder().AddJsonStream(Console.OpenStandardInput()).Build();
var values = settings.AsEnumerable().Where(e => e.Value != null).ToDictionary(e => e.Key, e => e.Value);
if (args.Length == 1)
{
    var connection = new DbConnectionStringBuilder { ConnectionString = values[args[0]] };
    values[args[0]] = "Server=" + connection["Server"];
}
Console.Write(JsonSerializer.Serialize(values));
