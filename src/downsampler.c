#include "downsampler.h"

int main(void) {
   int16_t sample;
   uint32_t count = 0;

   while (readIO(STDIN_FILENO, &sample, sizeof sample)) {
      if ((count % DECIMATION) == 0) {
         writeIO(STDOUT_FILENO, &sample, sizeof sample);
         writeIO(STDOUT_FILENO_2, &sample, sizeof sample);
      }

      count++;
   }

   return 0;
}