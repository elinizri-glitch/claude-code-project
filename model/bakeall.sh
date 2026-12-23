for a in 0 1 2 3; do python3 bake.py $a 32 4 > bk$a.log 2>&1; done; echo ALLDONE > bkdone
