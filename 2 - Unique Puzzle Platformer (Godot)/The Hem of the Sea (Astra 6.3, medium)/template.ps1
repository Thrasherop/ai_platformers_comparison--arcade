$ErrorActionPreference='Stop'
$url='https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/Godot_v4.7.2-stable_export_templates.tpz'
function Read-TemplateRange([long]$start,[long]$end){
 $req=[Net.HttpWebRequest]::Create($url)
 $req.AddRange($start,$end)
 $res=$req.GetResponse()
 if([int]$res.StatusCode -ne 206){throw 'range unsupported'}
 $stream=[IO.MemoryStream]::new()
 $res.GetResponseStream().CopyTo($stream)
 $res.Close()
 return ,$stream.ToArray()
}
$start=1281349702-65536
$data=Read-TemplateRange $start 1281349701
$i=[Text.Encoding]::ASCII.GetString($data).IndexOf('templates/windows_release_x86_64.exe')-46
if($i -lt 0 -or [BitConverter]::ToUInt32($data,$i) -ne 0x02014b50){throw 'missing template'}
$offset=[BitConverter]::ToUInt32($data,$i+42)
$size=[BitConverter]::ToUInt32($data,$i+20)
$bytes=Read-TemplateRange $offset ($offset+$size+512)
$skip=30+[BitConverter]::ToUInt16($bytes,26)+[BitConverter]::ToUInt16($bytes,28)
$zip=[IO.Compression.DeflateStream]::new([IO.MemoryStream]::new($bytes,$skip,$size),[IO.Compression.CompressionMode]::Decompress)
$out=[IO.File]::Create((Join-Path $PWD 'windows_release_x86_64.exe'))
$zip.CopyTo($out)
$out.Close()
$zip.Close()
(Get-Item windows_release_x86_64.exe).VersionInfo.ProductVersion
