// Linux regression test. The camera and image handles are inert test objects.
#include <cstdlib>
#include <poll.h>
#include <unistd.h>
#include "EDSDK.h"

extern "C" EdsUInt32 __wrap_EdsRelease(EdsBaseRef) { return 0; }

extern "C" EdsError __wrap_EdsDownloadEvfImage(EdsCameraRef, EdsEvfImageRef) {
    int fd = std::atoi(std::getenv("EVF_TEST_FD"));
    pollfd event{fd, POLLIN, 0};
    char reply;
    if (write(fd, "?", 1) != 1 || poll(&event, 1, 1000) != 1 ||
        read(fd, &reply, 1) != 1) {
        return EDS_ERR_INTERNAL_ERROR;
    }
    return reply == '+' ? EDS_ERR_OK : EDS_ERR_INVALID_HANDLE;
}
