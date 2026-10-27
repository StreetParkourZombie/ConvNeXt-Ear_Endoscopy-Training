$py = "D:\Master Exers\Deep Learning\.venv\Scripts\python.exe"
$script = "D:\Master Exers\Deep Learning\scripts\finish_all.py"
$env:PYTHONIOENCODING = "utf-8"
& $py -u $script *> "D:\Master Exers\Deep Learning\runs\finish_all_console.log"