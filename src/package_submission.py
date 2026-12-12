"""Bundle committed coursework and the local dashboard database for offline marking."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import subprocess
from build import ROOT, DB

def package():
    out = ROOT/'submission'
    out.mkdir(exist_ok=True)
    target = out/'Olist-semester-project.zip'
    git = ['git','-c',f'safe.directory={ROOT.as_posix()}','-C',str(ROOT)]
    if subprocess.check_output([*git,'status','--porcelain']).strip():
        raise RuntimeError('Commit project changes before packaging the submission.')
    with TemporaryDirectory(dir=out) as temp:
        staged = Path(temp)/target.name
        subprocess.run([*git,'archive','--format=zip','-o',str(staged),'HEAD'],check=True)
        with ZipFile(staged,'a',compression=ZIP_DEFLATED,compresslevel=6) as bundle:
            bundle.write(DB,'data/olist.sqlite')
        with ZipFile(staged) as bundle:
            if bundle.testzip() is not None:
                raise ValueError('Archive integrity check failed')
            for entry in ['README.md','data/olist.sqlite','reports/analysis.md','reports/presentation.html','reports/findings.png','reports/category_month.png','dashboard/app.py']:
                bundle.getinfo(entry)
        staged.replace(target)
    print(target)

if __name__=='__main__':
    package()
