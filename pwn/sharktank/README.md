# sharktank
```sh
pwn checksec --file main                                  
[*] '/home/kali/blahajCTF/pwn/sharktank/main'
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      Canary found
    NX:         NX enabled
    PIE:        PIE enabled
    RPATH:      b'.'
    Stripped:   No
    Debuginfo:  Yes
```

Running the binary we see this menu:
```
WELCOME TO SHARK TANK
(1) CREATE NEW ACCOUNT
(2) DELETE EXISTING ACCOUNT
(3) INCREASE INTEREST RATE
(4) RENAME STOCK TICKER
(5) ACCRUE INTEREST
WHAT IS YOUR CHOICE >
```

Here is what each of the options do:
1. Malloc an account with 0 <= idx < 8. Checks if account is deleted before creating. [**C**reate]
2. Frees existing account and sets deleted attribute to `true`. Checks idx < 8. Prints the account's principal and interest, and confirms if the user wants to free. [**R**ead/**D**elete]
3. Edit an account's interest (bytes 8-15) [**U**pdate]
4. Edit the first 8 bytes of `investment`, then exits the program with segfault (`puts(NULL)`)
5. Edit all account's principal (bytes 0-7) by multiplying with interest [**U**pdate]

Our goal seems to be to use option 4 as the last action. Which means before that, we need to overwrite `puts@GOT` with a oneshot gadget. We can use `one_gadget` to get the offsets. 

```sh
$ one_gadget ./libc.so.6
0x4c139 posix_spawn(rsp+0xc, "/bin/sh", 0, rbx, rsp+0x50, environ)
constraints:
  address rsp+0x60 is writable
  rsp & 0xf == 0
  rax == NULL || {"sh", rax, r12, NULL} is a valid argv
  rbx == NULL || (u16)[rbx] == NULL

0x4c140 posix_spawn(rsp+0xc, "/bin/sh", 0, rbx, rsp+0x50, environ)
constraints:
  address rsp+0x60 is writable
  rsp & 0xf == 0
  rcx == NULL || {rcx, rax, r12, NULL} is a valid argv
  rbx == NULL || (u16)[rbx] == NULL

0xd509f execve("/bin/sh", rbp-0x40, r13)
constraints:
  address rbp-0x38 is writable
  rdi == NULL || {"/bin/sh", rdi, NULL} is a valid argv
  [r13] == NULL || r13 == NULL || r13 is a valid envp
```

Playing around with the options, it seems impossible to even get any account above $0. But one bug that stands out is the bounds checking in option 2. Option 1 checks for 0 <= idx < 8 which is stricter than option's 2 check of idx < 8.

This means we are able to free negative indexes! In particular, we are able to free the `investment` variable by letting `idx = -1`.

Memory layout:
```
investment
accounts[0]
accounts[1]
accounts[2]
...
```

Since the class `Investment` is so large, freeing it will send it to the unsorted bin. When we create new accounts, it will then use a portion of the unsorted bin.

```
WHAT IS YOUR CHOICE > 2   
WHICH ACCOUNT WOULD WE LIKE TO DELETE? > -1
ACCOUNT AT -1
---
PRINCIPAL: 4.6520372961434848e-310, INTEREST: 5.4103167287241226e-315
FREE IT? (Y/N) >
```

When we try to free `investment`, it seems to print out random values for principal and interest. However, these are actually very useful! We can extract the actual bytes using python's `struct.pack("<d", my_float)` function!

In the source code, there is the line:
```c
  investment->stock_ticker = "SHARKCO\0";
```
The string `"SHARKCO\0"` is located at offset 0x210D in the binary. So by leaking the `principal` value of `investment` by attempting to free it, we can get a PIE leak! This allows us to calculate the address of `puts@GOT`.

The next step is to obtain a libc leak to get the address of oneshot gadget. To do this, we can:
1. Free `investment`
2. Create a new account
3. Read the values of the new account

This is because `investment` is freed into unsorted bin, and creating an account uses the first part of that chunk! The first 8 bytes is a libc address.

Example layout:
```c
investment = 0x55a2638d32a0
accounts[0] = 0x55a2638d38c0
accounts[1] = 0x55a2638d38e0
accounts[2] = 0x55a2638d3900
accounts[3] = 0x55a2638d32a0 // Same as investment!
...
0x55a2638d32a0: 0x00007f66de94e130 // libc address
```
Using the libc leak, we can then calculate the address of our oneshot gadget!

Now we just need to change the first 8 bytes of `accounts[3]` to `puts@GOT`, then use option 4 to change the value to the address of our oneshot.

In fact, we can change the first 8 bytes of an account to whatever we want as long as it is non-zero. 
1. Use Python's `struct.unpack` function convert `old` and `new` principal values to `double`. 
2. Compute `interest = new / old`. 
3. Edit interest using option 3
4. Trigger option 5 to change the value.

After making the changes, we trigger the oneshot and get the flag: `blahaj{we're_not_staying_afloat_we're_going_bankrupt}`