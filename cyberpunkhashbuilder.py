from inlcppmangle import AccessSpecifier, ResolutionSpecifier, UnqualifiedID, IDExpression, TypeID, ParametersDeclarator, CVQualifierSeq, mangle_defs
import argparse, zlib, hashlib
from itertools import product
from collections import namedtuple

def OptionalResolutionSpec(s):
    if s == 'global':
        return ''
    return ResolutionSpecifier(s)

def EnclosedParams(s):
    return ParametersDeclarator(f'({s})')

arg_parser = argparse.ArgumentParser()
arg_parser.add_argument("-a", "--access", type=AccessSpecifier, nargs='*', help='access specifier(s); public, private, protected')
arg_parser.add_argument("-r", "--resolution", type=OptionalResolutionSpec, default='global', help='resolution specifier; global, static, virtual')
arg_parser.add_argument("-t", "--types", type=TypeID, nargs='*', help='function return or variable type(s)')
arg_parser.add_argument("-s", "--scopes", type=IDExpression, nargs='*', help='scope/namespace(s)')
arg_parser.add_argument("-n", "--names", type=UnqualifiedID, nargs='+', help='name(s)')
arg_parser.add_argument("-p", "--params", type=EnclosedParams, help='parameters; parameter typenames in order (e.g. "float,float", "class MyClass*, void*, int")')
arg_parser.add_argument("-q", "--cv", type=CVQualifierSeq, nargs='*', help='cv-qualifiers; const, volatile')

ArgsTuples = namedtuple('ArgsTuples', ['access', 'type', 'scope', 'name'])

def build_mangled_defs_hashmap(arg_access, arg_resolution, arg_types, arg_scopes, arg_names, arg_params, arg_cv):
    raw_defs = []
    for combo in product(arg_access or [None], arg_types or [None], arg_scopes or [None], arg_names):
        args_tuple = ArgsTuples(*combo)
        raw_defs.append(
            f'{f'{args_tuple.access or ''} {arg_resolution or ''}'.strip()} '
            f'{args_tuple.type or ''} '
            f'{f'{args_tuple.scope}::' if args_tuple.scope else ''}'
            f'{args_tuple.name}'
            f'{arg_params or ''} '
            f'{' '.join(str(qual) for qual in arg_cv) if arg_cv else ''}'.strip()
        )
    return {zlib.adler32(mangled.encode('utf-8')): mangled for mangled in mangle_defs(raw_defs)}

def main(argv=None):
    parsed_args = arg_parser.parse_args(argv)
    return build_mangled_defs_hashmap(
        parsed_args.access, 
        parsed_args.resolution, 
        parsed_args.types, 
        parsed_args.scopes, 
        parsed_args.names, 
        parsed_args.params, 
        parsed_args.cv
    )

if __name__ == "__main__":
    result = main()
    for key, value in result.items():
        print(f'{value} {key}')
