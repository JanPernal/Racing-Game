# slot.py <name> <n> command...: runs the command while holding one of n places, so that many builders share the computer without choking it.
import fcntl, os, subprocess, sys, time
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'slots'); os.makedirs(d, exist_ok=True); name, n = sys.argv[1], int(sys.argv[2])
while True:
    for k in range(n):
        f = open(os.path.join(d, f'{name}{k}'), 'w')
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: f.close(); continue
        sys.exit(subprocess.call(sys.argv[3:]))
    time.sleep(.2)
