from setuptools import setup, Extension
import numpy

from setuptools.command.build_py import build_py as _build_py

class build_py(_build_py):
    def run(self):
        self.run_command("build_ext")
        return super().run()


module1 = Extension('_lib_solver', 
                    sources = ['lib_solver.i', '../src/Solver.cpp'], 
                    swig_opts = ["-c++", "-Wall", "-I.", "-I./include/armanpy/"], 
                    include_dirs = ['./include/armanpy/', numpy.get_include()],
                    libraries = ['m', 'z', 'armadillo'])

setup (name = 'lib_solver',
       py_modules = ['lib_solver'],
       cmdclass = {'build_py' : build_py}, 
       version = '1.0',
       options = {"build_ext": {"inplace": False}},
       description = 'This is the package for the c++ solver',
       ext_modules = [module1])