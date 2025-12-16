# heap101
```sh
pwn checksec --file chall_patched
[*] '/home/kali/blahajCTF/pwn/heap101/chall_patched'
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        No PIE (0x3fe000)
    RUNPATH:    b'.'
    Stripped:   No
```

Running the binary, we get the following menu:
```
Did you watch one battle after another?

What time is it?
[1] Come up with an answer
[2] Modify your answer
[3] Forget your answer
[4] Remember your answer
[5] Just give up
```

For this challenge, we are given standard CRUD operations, as well as 2 additional operations "give up" which calls puts and goodbye which calls puts(goodbye_msg).
- Create: Allocate chunks of maximum size 0x40
- Update: Edit first 8 bytes of chunk
- Delete: Frees, but doesn't set pointer to NULL.
- Read: Call puts on chunk

There is a clear **UAF** vulnerability in option 3, which doesn't set the pointer to NULL after freeing. This means we can both read and edit the chunk.

Another feature used is safe linking, which is done using:
```c
#define PROTECT_PTR(pos, ptr) \
  ((__typeof (ptr)) ((((size_t) pos) >> 12) ^ ((size_t) ptr)))
```

For example, if the tcache contains a pointer to `0x122a46c0`, it will be stored in memory as `0x122b6464 = 0x122a46c0 ^ (0x122a46c0 >> 12)`

The end of the linked list points to NULL, so whatever is stored in memory will be the XOR key. We can leak the XOR key by reading the first freed chunk.

Next, our goal is to achieve arbitrary write. Since the binary only has "Partial RELRO", we can probably overwrite GOT entries. 

We can achieve arbitrary write by creating a fake chunk at `chunk_addrs` at address `0x4040C0`.
1. Poison tcache to set the pointer to `chunk_addrs`
2. Allocate a chunk at `chunk_addrs`. In my script, this will be chunk at index 6.
3. Call `edit(6)` to our target address
4. Call `edit(0)` to write the target value at the target address

Using this, our goal is to overwrite `puts@GOT` with `system` and `goodbye_msg` to `/bin/sh` so when we do option 5 it calls `system("/bin/sh")`.

First we need to leak libc address. However in the standard options 1-4, there is nothing we can use to leak libc. Let's look at the exit options. There are 2 ways to exit the program:
1. Option 5: Give up. This calls `puts(goodbye_msg)` so it isn't useful.
2. Invalid option. This calls `goodbye(goodbye_msg)`. `goodbye` is a pointer to an address `leave` which again points to `puts`.

The second option is useful! Because if we overwrite the address of `leave` with `main`, we can loop back to `main`!
Furthermore, at the start of `main`, it calls `puts(entry_msg)`. So if we overwrite `entry_msg` to point to a GOT entry like puts, we can get libc leak!

After getting libc leak, we are done. We just need to do our writes and trigger option 5.
Flag: `blahaj{T1m3_d03sn7_3x1s7_y37_1t_c0n7r0l5_u5_4nyw4y_0ae81abd2f}`