"""Runs g62.py with its workers forked, so that they know scenario 41 (first gp call stopped with KeyError 'S41', before any score). Frozen files unchanged. python3 one.py gp [tag]"""
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor

import g62 as M

M.Q.ProcessPoolExecutor = lambda n: ProcessPoolExecutor(n, mp_context=mp.get_context("fork"))
M.main(*sys.argv[1:])
