/* P2 helper: open(2) a path fixed at compile time (-DTARGET="..."), write one byte. Exit 0 on success, else errno. */
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
int main(void) {
  int fd = open(TARGET, O_WRONLY | O_CREAT | O_TRUNC, 0644);
  if (fd < 0) return errno ? errno : 1;
  if (write(fd, "x", 1) != 1) return 2;
  return close(fd) == 0 ? 0 : 3;
}
