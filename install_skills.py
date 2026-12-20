"""Install the seven bundled agent skills into a project's local skills directory."""
import argparse
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

def install(bundle, target):
    target=Path(target).resolve(); files=[]
    with ZipFile(bundle) as z:
        for item in z.infolist():
            if item.is_dir(): continue
            parts=PurePosixPath(item.filename).parts
            if len(parts)<3 or parts[0]!='skills' or any(x in ('..','.') for x in parts) or '\\' in item.filename:
                raise ValueError(f'Invalid archive entry: {item.filename}')
            path=(target / Path(*parts[1:])).resolve()
            if not path.is_relative_to(target): raise ValueError('Unsafe path')
            content=z.read(item)
            if path.exists() and path.read_bytes()!=content: raise FileExistsError(f'Conflicting existing file: {path}')
            files.append((path,content))
        for path,content in files:
            path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(content)
    return len(files)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--dest',default='.agents/skills'); a=p.parse_args(); print(f'Installed {install(Path(__file__).with_name("skills-bundle.zip"),a.dest)} files to {a.dest}')
