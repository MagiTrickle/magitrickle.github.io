#!/usr/bin/env python3
#
# usign - tiny signify replacement
# Python 3 port of main.c
#
# Copyright (C) 2015 Felix Fietkau <nbd@openwrt.org>
#
# Permission to use, copy, modify, and/or distribute this software for any
# purpose with or without fee is hereby granted, provided that the above
# copyright notice and this permission notice appear in all copies.
#
# THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
# WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
# MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
# ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
# WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
# ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
# OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
#
# Requires: pip install cryptography

import sys
import os
import struct
import base64
import hashlib
import getopt

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey, Ed25519PublicKey,
    )
    from cryptography.hazmat.primitives.serialization import (
        Encoding, PublicFormat,
    )
    from cryptography.exceptions import InvalidSignature
except ImportError:
    print("Missing dependency: pip install cryptography", file=sys.stderr)
    sys.exit(1)

# Constants from edsign.h / ed25519.h
EDSIGN_PUBLIC_KEY_SIZE  = 32
EDSIGN_SECRET_KEY_SIZE  = 32
EDSIGN_SIGNATURE_SIZE   = 64

# Binary struct layouts (little-endian, matching usign on Linux x86-64)
# struct pubkey: pkalg[2] + fingerprint[8] + pubkey[32] = 42 bytes
PUBKEY_FMT  = '<2s8s32s'
PUBKEY_SIZE = struct.calcsize(PUBKEY_FMT)   # 42

# struct seckey: pkalg[2] + kdfalg[2] + kdfrounds(u32) + salt[16] +
#                checksum[8] + fingerprint[8] + seckey[64] = 104 bytes
SECKEY_FMT  = '<2s2sI16s8s8s64s'
SECKEY_SIZE = struct.calcsize(SECKEY_FMT)   # 104

# struct sig: pkalg[2] + fingerprint[8] + sig[64] = 74 bytes
SIG_FMT     = '<2s8s64s'
SIG_SIZE    = struct.calcsize(SIG_FMT)      # 74

CMD_NONE        = 0
CMD_VERIFY      = 1
CMD_SIGN        = 2
CMD_FINGERPRINT = 3
CMD_GENERATE    = 4


def fingerprint_u64(fp):
    """Convert 8-byte fingerprint to uint64 (big-endian interpretation)."""
    val = 0
    for b in fp[:8]:
        val = (val << 8) | b
    return val


def open_file(filename, read):
    """Open a file for reading or writing; '-' maps to stdin/stdout."""
    if filename == '-':
        return sys.stdin.buffer if read else sys.stdout.buffer
    try:
        return open(filename, 'rb' if read else 'wb')
    except OSError:
        return None


def file_error(filename, read, quiet, cmd):
    if not quiet or cmd != CMD_VERIFY:
        op = "reading" if read else "writing"
        print(f"Cannot open file '{filename}' for {op}", file=sys.stderr)
    sys.exit(1)


def get_file(filename):
    """Read a signify-format file: discard the comment line, return the rest."""
    f = open_file(filename, True)
    if f is None:
        return None
    try:
        # Skip the "untrusted comment: ..." header line
        while True:
            line = f.readline()
            if not line:
                print("Premature end of file", file=sys.stderr)
                sys.exit(1)
            if b'\n' in line:
                break
        data = f.read()
    finally:
        if filename != '-':
            f.close()
    return data.strip()


def get_base64_file(filename, size):
    """Read and base64-decode a signify-format file; return bytes or None."""
    data = get_file(filename)
    if data is None:
        return None
    try:
        decoded = base64.b64decode(data)
    except Exception:
        return None
    if len(decoded) != size:
        return None
    return decoded


def write_file(name, fingerprint, prefix, comment, encoded):
    """Write a signify-format file with a comment header line."""
    if name == '-':
        f = sys.stdout.buffer
        own = False
    else:
        f = open_file(name, False)
        if f is None:
            print(f"Cannot open file '{name}' for writing", file=sys.stderr)
            sys.exit(1)
        own = True
    try:
        if comment:
            header = comment.encode()
        else:
            header = f'{prefix} {fingerprint_u64(fingerprint):016x}'.encode()
        f.write(b'untrusted comment: ' + header + b'\n')
        f.write(encoded + b'\n')
    finally:
        if own:
            f.close()


def ed25519_prepare(key):
    """Clamp an Ed25519 scalar in-place (mirrors ed25519_prepare() in ed25519.h)."""
    key[0] &= 0xf8
    key[31] &= 0x7f
    key[31] |= 0x40


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def do_verify(msgfile, pubkeyfile, pubkeydir, sigfile, quiet):
    f = open_file(msgfile, True)
    if f is None:
        print("Cannot open message file", file=sys.stderr)
        return 1

    sig_data = get_base64_file(sigfile, SIG_SIZE)
    if sig_data is None:
        print("Failed to decode signature", file=sys.stderr)
        if msgfile != '-':
            f.close()
        return 1

    pkalg, fingerprint, sig_bytes = struct.unpack(SIG_FMT, sig_data)
    if pkalg != b'Ed':
        print("Failed to decode signature", file=sys.stderr)
        if msgfile != '-':
            f.close()
        return 1

    actual_pubkeyfile = pubkeyfile
    if not actual_pubkeyfile:
        actual_pubkeyfile = os.path.join(
            pubkeydir, f'{fingerprint_u64(fingerprint):016x}')

    pk_data = get_base64_file(actual_pubkeyfile, PUBKEY_SIZE)
    if pk_data is None or struct.unpack(PUBKEY_FMT, pk_data)[0] != b'Ed':
        print("Failed to decode public key", file=sys.stderr)
        if msgfile != '-':
            f.close()
        return 1

    _, _, pubkey_bytes = struct.unpack(PUBKEY_FMT, pk_data)

    try:
        message = f.read()
    finally:
        if msgfile != '-':
            f.close()

    try:
        Ed25519PublicKey.from_public_bytes(pubkey_bytes).verify(sig_bytes, message)
    except (InvalidSignature, Exception):
        if not quiet:
            print("verification failed", file=sys.stderr)
        return 1

    if not quiet:
        print("OK", file=sys.stderr)
    return 0


def do_sign(msgfile, seckeyfile, sigfile, comment):
    sk_data = get_base64_file(seckeyfile, SECKEY_SIZE)
    if sk_data is None:
        print("Failed to decode secret key", file=sys.stderr)
        return 1

    pkalg, _, kdfrounds, _, _, fingerprint, seckey_raw = struct.unpack(SECKEY_FMT, sk_data)
    if pkalg != b'Ed':
        print("Failed to decode secret key", file=sys.stderr)
        return 1
    if kdfrounds != 0:
        print("Password protected secret keys are not supported", file=sys.stderr)
        return 1

    try:
        with open(msgfile, 'rb') as mf:
            message = mf.read()
    except OSError as e:
        print(f"Cannot open message file: {e}", file=sys.stderr)
        return 1

    # seckey_raw[0:32] is the private seed (clamped random bytes stored by generate)
    priv_key = Ed25519PrivateKey.from_private_bytes(seckey_raw[:32])
    sig_bytes = priv_key.sign(message)

    sig_struct = struct.pack(SIG_FMT, b'Ed', fingerprint, sig_bytes)
    encoded = base64.b64encode(sig_struct)
    write_file(sigfile, fingerprint, "signed by key", comment, encoded)
    return 0


def do_fingerprint(seckeyfile, pubkeyfile, sigfile):
    fp = None

    if seckeyfile:
        data = get_base64_file(seckeyfile, SECKEY_SIZE)
        if data is not None:
            fp = struct.unpack(SECKEY_FMT, data)[5]  # fingerprint field

    if fp is None and pubkeyfile:
        data = get_base64_file(pubkeyfile, PUBKEY_SIZE)
        if data is not None:
            fp = struct.unpack(PUBKEY_FMT, data)[1]

    if fp is None and sigfile:
        data = get_base64_file(sigfile, SIG_SIZE)
        if data is not None:
            fp = struct.unpack(SIG_FMT, data)[1]

    if fp is None:
        return 1

    print(f'{fingerprint_u64(fp):016x}')
    return 0


def do_generate(seckeyfile, pubkeyfile, comment):
    fingerprint = os.urandom(8)
    salt        = os.urandom(16)

    # Generate secret key: 32 random bytes, clamped (matching usign generate())
    seckey_seed = bytearray(os.urandom(EDSIGN_SECRET_KEY_SIZE))
    ed25519_prepare(seckey_seed)

    # Derive public key; treat the clamped bytes as the Ed25519 seed
    priv_key    = Ed25519PrivateKey.from_private_bytes(bytes(seckey_seed))
    pub_bytes   = priv_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)

    # Full 64-byte seckey field: private seed (32) + public key (32)
    seckey_full = bytes(seckey_seed) + pub_bytes

    # Checksum: first 8 bytes of SHA-512(seckey_full)  — matches generate() in main.c
    checksum = hashlib.sha512(seckey_full).digest()[:8]

    sk_struct = struct.pack(SECKEY_FMT,
                            b'Ed', b'BK', 0,
                            salt, checksum, fingerprint, seckey_full)
    write_file(seckeyfile, fingerprint, "private key", comment,
               base64.b64encode(sk_struct))

    pk_struct = struct.pack(PUBKEY_FMT, b'Ed', fingerprint, pub_bytes)
    write_file(pubkeyfile, fingerprint, "public key", comment,
               base64.b64encode(pk_struct))

    return 0


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def usage(prog):
    print(
        f"Usage: {prog} <command> <options>\n"
        "Commands:\n"
        "  -V:\t\t\tverify (needs at least -m and -p|-P)\n"
        "  -S:\t\t\tsign (needs at least -m and -s)\n"
        "  -F:\t\t\tprint key fingerprint of public/secret key or signature\n"
        "  -G:\t\t\tgenerate a new keypair (needs at least -p and -s)\n"
        "Options:\n"
        "  -c <comment>: \tadd comment to keys\n"
        "  -m <file>:\t\tmessage file\n"
        "  -p <file>:\t\tpublic key file (verify/fingerprint only)\n"
        "  -P <path>:\t\tpublic key directory (verify only)\n"
        "  -q:\t\t\tquiet (do not print verification result, use return code only)\n"
        "  -s <file>:\t\tsecret key file (sign/fingerprint only)\n"
        "  -x <file>:\t\tsignature file (defaults to <message file>.sig)\n",
        file=sys.stderr,
    )
    return 1


def main():
    prog       = sys.argv[0]
    pubkeyfile = None
    pubkeydir  = None
    sigfile    = None
    seckeyfile = None
    comment    = None
    quiet      = False
    msgfile    = None
    cmd        = CMD_NONE

    try:
        opts, _ = getopt.getopt(sys.argv[1:], 'FGSVc:m:P:p:qs:x:')
    except getopt.GetoptError:
        sys.exit(usage(prog))

    for opt, val in opts:
        if opt in ('-V', '-S', '-F', '-G'):
            if cmd != CMD_NONE:
                sys.exit(usage(prog))
            cmd = {'-V': CMD_VERIFY, '-S': CMD_SIGN,
                   '-F': CMD_FINGERPRINT, '-G': CMD_GENERATE}[opt]
        elif opt == '-c':
            comment = val
        elif opt == '-m':
            msgfile = val
        elif opt == '-P':
            pubkeydir = val
        elif opt == '-p':
            pubkeyfile = val
        elif opt == '-s':
            seckeyfile = val
        elif opt == '-x':
            sigfile = val
        elif opt == '-q':
            quiet = True

    if not sigfile and msgfile:
        if msgfile == '-':
            print("Need signature file when reading message from stdin",
                  file=sys.stderr)
            sys.exit(1)
        sigfile = msgfile + '.sig'

    if cmd == CMD_VERIFY:
        if (not pubkeyfile and not pubkeydir) or not msgfile:
            sys.exit(usage(prog))
        sys.exit(do_verify(msgfile, pubkeyfile, pubkeydir, sigfile, quiet))

    elif cmd == CMD_SIGN:
        if not seckeyfile or not msgfile or not sigfile:
            sys.exit(usage(prog))
        sys.exit(do_sign(msgfile, seckeyfile, sigfile, comment))

    elif cmd == CMD_FINGERPRINT:
        if sum(bool(x) for x in (seckeyfile, pubkeyfile, sigfile)) != 1:
            print("Need one secret/public key or signature", file=sys.stderr)
            sys.exit(usage(prog))
        sys.exit(do_fingerprint(seckeyfile, pubkeyfile, sigfile))

    elif cmd == CMD_GENERATE:
        if not seckeyfile or not pubkeyfile:
            sys.exit(usage(prog))
        sys.exit(do_generate(seckeyfile, pubkeyfile, comment))

    else:
        sys.exit(usage(prog))


if __name__ == '__main__':
    main()