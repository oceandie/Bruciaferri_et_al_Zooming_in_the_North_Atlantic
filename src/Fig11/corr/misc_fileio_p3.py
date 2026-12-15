'''
Created on May 16, 2013

@author: hadlr
'''
import pickle
import os
import glob
import subprocess
from subprocess import Popen,PIPE
import numpy as np
#from Scientific.IO.NetCDF import NetCDFFile
'''
def ncwrite(filename,dict,dim_keys):
  
    filename - netcdf file name
    dict - dictionary containing names and data of all variables to be written. 
            Note that each variable has to either be a dimension or a variable dependent on all dims listed 
    dim_keys - list of names (strings) of dimensions in order that they are referred to in other variables
    
    
    file = NetCDFFile(filename, 'w')
    
    nlist=[]
    for dim in dim_keys:
        n = len(dict[dim])
        nlist.append('n'+dim)
        file.createDimension('n'+dim,n)   #Create dimension
        x = file.createVariable('n'+dim, 'd', ('n'+dim,)) 
        x[:] = dict[dim]             # put data in dimension variable

    var_keys = list( set(dict.keys()) - set(dim_keys) )
    for var in var_keys:
        data = file.createVariable(var, 'd', tuple(nlist))
        data[:] = dict[var]
 
    file.close()
'''

def picklesave(dict_out,fileout):
    '''
    Wrapper for saving dictionary.
    
    Args:
        dict_out - dictionary
        fileout - filename to save to
    '''
    output=open(fileout,'wb')
    pickle.dump(dict_out,output)
    output.close()
    print(fileout+' saved')
 

def pickleread(filename):
    '''Wrapper for reading from a pickled dictionary
    
    Usage: d = readpick('file.pck')
    '''
    res = pickle.load( open(filename, "rb" ) )
    return res

def pickleread2(filename):
    '''Wrapper for reading from a pickled dictionary
    
    Usage: d = readpick('file.pck')
    '''
    res = pickle.load( open(filename, "rb" ),encoding='latin1' )
    return res


def spawn(cmd):
    """
    NAME:
        SPAWN

    DESCRIPTION:
        Runs OS commands and returns (stdout,stderr) as a tuple.

    USAGE: 
        (stdout,stderr) = spawn(cmd)

    INPUTS:
         cmd - tuple containing arguments to be passed to subprocess.Popen()
        
    OUTPUTS:
        stdout - list containing standard output stream.
        stderr - list containing standard error stream.
        
    AUTHOR:
        Chris Roberts (hadrr)

    LAST MODIFIED: 
        2013-03-28 - created (hadrr)
    """
    class SpawnError(Exception):
        pass
    
    try:
        p = Popen(cmd,stdout=PIPE,stderr=PIPE)
        (stdout,stderr) = p.communicate()
        return (stdout,stderr)
    except Exception as err:
        raise SpawnError('spawn failed:',err)


