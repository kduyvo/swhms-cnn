#include "frameSettings.h"
#include "helperIO.h"
#include "midiStructs.h"
#include "swhms.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>

int main(int argc, char *argv[]) {

   pid_t swhms_test;
   int audio_pipe[2];
   int opcode_pipe[2];
   int instrument_pipe[2];
   int info_pipe[2];
   int command_pipe[2];
   pipe(audio_pipe);
   pipe(info_pipe);
   pipe(command_pipe);
   pipe(instrument_pipe);
   pipe(opcode_pipe);

   swhms_test = fork();
   if (swhms_test == 0) {
      dupIO(audio_pipe[0], swhmsInAudio);
      dupIO(opcode_pipe[0], swhmsInOpcode);
      dupIO(instrument_pipe[0], swhmsInInstrument);
      dupIO(info_pipe[1], swhmsOutInfo);
      dupIO(command_pipe[1], swhmsOutCommand);

      execl("./swhms", "swhms", NULL);
      exit(1);
   }
   uint16_t window[256 * 10];
   uint8_t command;
   struct processedPacket buffer;
   int fd;
   if (argc == 2)
      fd = open(argv[1], O_RDONLY);
   else
      exit(1);
   sleep(20);
   read(fd, &window, sizeof window);
   struct timespec start, end;
   clock_gettime(CLOCK_MONOTONIC, &start);
   write(audio_pipe[1], window, sizeof window);
   read(info_pipe[0], &buffer, sizeof buffer);
   read(command_pipe[0], &command, sizeof command);
   clock_gettime(CLOCK_MONOTONIC, &end);
   double time_ms = (end.tv_sec - start.tv_sec) * 1000.0 +
                    (end.tv_nsec - start.tv_nsec) / 1000000.0;
   printf("time: %.3f ms\n", time_ms);

   close(fd);
   // close(audio_pipe[0]);
   // close(audio_pipe[1]);
   // close(frame_pipe[0]);
   // close(frame_pipe[1]);
   return 0;
}
