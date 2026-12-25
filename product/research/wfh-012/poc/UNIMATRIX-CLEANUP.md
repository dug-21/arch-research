# ~/.unimatrix cleanup candidates (LIST ONLY, nothing deleted)

Generated 2026-12-25T12:15:09Z by factory-poc, read-only. Test: a subdir of /home/vscode/.unimatrix with neither `root` nor `remote.json`, no `*.sock` anywhere beneath it, and no open file under it per `lsof +D`. Never listed: 416a3d71d27ae1c1, testplatform, bin, pkg, install.json. The 2026-12-23 entries appear only because they passed the same test.

Caveat: `fuser -m` was also run but reports at mount granularity, so it cannot discriminate. The not-held check rests on `lsof +D`. A dir can become held between this listing and any deletion, so re-check immediately before you delete.

| dir | du (KiB) | mtime (UTC) |
|---|---:|---|
| 7f4a367c7034ceea | 20 | 2026-12-23T17:19:49Z |
| bf51cb38840b144d | 24 | 2026-12-23T17:21:25Z |
| 25e07188537601ad | 28 | 2026-12-23T17:23:44Z |
| 5e148efccc77374e | 24 | 2026-12-23T17:25:50Z |
| 032fe97653f89f37 | 20 | 2026-12-23T17:26:31Z |
| a7effbc91daa5745 | 20 | 2026-12-23T17:31:02Z |
| ba83968907c451d2 | 28 | 2026-12-23T17:32:28Z |
| 6eb3886a8874cdfb | 24 | 2026-12-23T17:33:32Z |
| 5998980eb67ed764 | 24 | 2026-12-23T17:34:26Z |
| 54df40d5cfbca98a | 28 | 2026-12-23T17:36:21Z |
| 09f35f498cad96fb | 24 | 2026-12-23T17:37:53Z |
| d1e80a3a964547bc | 24 | 2026-12-23T17:41:46Z |
| e593e09144540faa | 24 | 2026-12-23T17:48:23Z |
| 9cb6a350ac9536be | 24 | 2026-12-23T18:36:14Z |
| e714bfa25b0e1f0b | 24 | 2026-12-23T18:42:23Z |
| 34773fde9d03d7ad | 28 | 2026-12-23T18:42:27Z |
| acc6a94e4386559e | 24 | 2026-12-23T18:43:01Z |
| fe719fb3cc48560c | 28 | 2026-12-23T18:45:04Z |
| 689bcee528dbf139 | 24 | 2026-12-23T18:45:26Z |
| 300667030beaabaf | 24 | 2026-12-23T18:45:59Z |
| 48e6790fce18eeb5 | 24 | 2026-12-23T18:50:40Z |
| a6839b48dd44ca8d | 8 | 2026-12-25T04:33:13Z |
| b6b7324c73f1557e | 8 | 2026-12-25T04:33:13Z |
| d1b4bc4b5f39fb8a | 8 | 2026-12-25T04:33:13Z |
| e23e06409920be43 | 8 | 2026-12-25T04:33:13Z |
| 932dce2e8e0e6817 | 8 | 2026-12-25T04:33:14Z |
| d3e6a29a7439b87e | 8 | 2026-12-25T04:33:14Z |
| 7f9e443e17c5265b | 8 | 2026-12-25T04:34:04Z |
| b3d99c8c6e3a825c | 8 | 2026-12-25T04:34:04Z |
| e5271c42f12269b6 | 8 | 2026-12-25T04:34:05Z |
| 31e175a161c3b81c | 8 | 2026-12-25T04:34:06Z |
| cff47d6294717121 | 8 | 2026-12-25T04:34:06Z |
| 06844cc06e7864ba | 8 | 2026-12-25T05:21:29Z |
| 72373a87e3a1a149 | 8 | 2026-12-25T05:21:29Z |
| abf24e0d04fedf11 | 8 | 2026-12-25T05:21:29Z |
| c975b02f06d4ff13 | 8 | 2026-12-25T05:21:29Z |
| 90b0b6081741c3de | 8 | 2026-12-25T05:21:31Z |
| 9cfe3d4fc1b2ec8e | 8 | 2026-12-25T05:21:31Z |
| 1b3ee5c1089c832d | 8 | 2026-12-25T05:31:15Z |
| 400862065fdd0d62 | 8 | 2026-12-25T05:31:15Z |
| 4f0aaff59e1a9866 | 8 | 2026-12-25T05:31:15Z |
| 5ba1309a2e490636 | 8 | 2026-12-25T05:31:15Z |
| 922f1d2a7f3bd05a | 8 | 2026-12-25T05:31:17Z |
| d901bb9f53ec49b8 | 8 | 2026-12-25T05:31:17Z |
| 80c9d15e5d087f52 | 1192 | 2026-12-25T05:38:39Z |
| e533c571a3746fbf | 324 | 2026-12-25T05:54:01Z |
| 836ed045d2459edf | 324 | 2026-12-25T05:54:04Z |
| 0952ec4c92d045e3 | 400 | 2026-12-25T05:54:21Z |
| 2b5989fb900b8bcd | 368 | 2026-12-25T05:54:36Z |
| 367ce48ad0678e9b | 1236 | 2026-12-25T05:54:51Z |
| 7afbed3c866cca4d | 324 | 2026-12-25T05:59:33Z |
| e874d694447d9272 | 324 | 2026-12-25T05:59:34Z |
| 32adb9b20da37ed4 | 368 | 2026-12-25T05:59:42Z |
| 9aea83edc5a3e6ab | 324 | 2026-12-25T06:03:39Z |

**Total: 54 dirs, 5880 KiB (5.7 MiB)**
