#ifndef FRAME_PROCESSOR_CNN_H
#define FRAME_PROCESSOR_CNN_H

#include "downsampler.h"
#include "frameSettings.h"
#include "helperIO.h"
#include <fcntl.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

#define CNN_FRAME_SIZE 128

enum fdFrameProcessor {
   frameProcessorInFrame = 100,
   frameProcessorOutFrequency,
   frameProcessorOutAmplitude,
};

void downsamplerProcess(pid_t child[], int pipefd[][2]);
void spectrogramProcess(pid_t child[], int pipefd[][2]);
void cnnProcess(pid_t child[], int pipefd[][2]);
void envelopeProcess(pid_t child[], int pipefd[][2]);
#endif // FRAME_PROCESSOR_H