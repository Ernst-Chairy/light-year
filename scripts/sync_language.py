"""Embed one small shared locale helper in existing static entry-point scripts.

This avoids extra network round trips and changes to the exact Worker route allowlists.
Run after editing home/language.js or adding a bilingual controller.
"""
from pathlib import Path
import argparse
ROOT=Path(__file__).resolve().parents[1]
CONTROLLERS=(
 'home/home.js','blog/blog.js','lab/shared.js','career/career.js',
 'learn/portal.js','learn/learn.js','learn/non-life/course.js',
 'learn/career-roadmap/roadmap.js','learn/excel/course.js',
 'learn/english/course.js','learn/japanese/course.js',
 'epoch/atlas.js','universe/atlas.js','universe/light-time/light-time.js',
)
BEGIN='/* BEGIN shared language preference (generated) */\n'
END='/* END shared language preference (generated) */\n'
def main():
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
 prefix=BEGIN+(ROOT/'home/language.js').read_text().rstrip()+'\n'+END
 drift=[]
 for rel in CONTROLLERS:
  path=ROOT/rel; old=path.read_text()
  body=old.split(END,1)[1] if old.startswith(BEGIN) else old
  new=prefix+body
  if old!=new:
   if args.check:drift.append(rel)
   else:path.write_text(new)
 if drift:raise SystemExit('Out-of-date language helper: '+', '.join(drift))
 print(f'Language helper synchronized in {len(CONTROLLERS)} controllers')
if __name__=='__main__':main()
