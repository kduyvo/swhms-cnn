#define _GNU_SOURCE
#include "frameProcessorCNN.h"

static void term_handler(int) {
   // kill(0, SIGTERM);
   return;
}

enum children { cnn, envelope, downsampler, spectrogram, NUM_CHILDREN };

enum pipefds { downsamplerOut1, downsamplerOut2, spectrogramOut, NUM_PIPES };

int main(void) {
   printf("test1\n");
   signal(SIGTERM, term_handler);
   // signal(SIGINT, term_handler);
   int pipefd[NUM_PIPES][2];
   pid_t child[NUM_CHILDREN];
   pipeInit(pipefd, NUM_PIPES);
   downsamplerProcess(child, pipefd);
   spectrogramProcess(child, pipefd);
   cnnProcess(child, pipefd);
   envelopeProcess(child, pipefd);
   leaveOpen(pipefd, NUM_PIPES, NULL, 0);
   while (wait(NULL) > 0)
      ;
   exit(0);
}

void downsamplerProcess(pid_t child[], int pipefd[][2]) {
   child[downsampler] = fork();
   if (child[downsampler] == 0) {
      int openList[] = {pipefd[downsamplerOut1][1], pipefd[downsamplerOut2][1]};
      int openLen = sizeof(openList) / sizeof(int);
      leaveOpen(pipefd, NUM_PIPES, openList, openLen);
      dupIO(frameProcessorInFrame, STDIN_FILENO);
      dupIO(pipefd[downsamplerOut1][1], STDOUT_FILENO);
      dupIO(pipefd[downsamplerOut2][1], STDOUT_FILENO_2);
      closefds(openList, openLen);
      execl("./downsampler", "downsampler", NULL);
      perror("execl(): downsampler");
      exit(-1);
   } else if (child[downsampler] < 0) {
      perror("fork");
      exit(-1);
   }
   return;
}

void spectrogramProcess(pid_t child[], int pipefd[][2]) {
   child[spectrogram] = fork();
   if (child[spectrogram] == 0) {
      int openList[] = {pipefd[downsamplerOut1][0], pipefd[spectrogramOut][1]};
      int openLen = sizeof(openList) / sizeof(int);
      leaveOpen(pipefd, NUM_PIPES, openList, openLen);
      dupIO(pipefd[spectrogramOut][1], STDOUT_FILENO);
      dupIO(pipefd[downsamplerOut1][0], STDIN_FILENO);
      closefds(openList, openLen);
      execlp("python3", "python3", "../python/spec_stdout.py", NULL);
      perror("execl(): spectrogram");
      exit(-1);
   } else if (child[spectrogram] < 0) {
      perror("fork");
      exit(-1);
   }
   return;
}

void cnnProcess(pid_t child[], int pipefd[][2]) {
   child[cnn] = fork();
   if (child[cnn] == 0) {
      int openList[] = {pipefd[spectrogramOut][0]};
      int openLen = sizeof(openList) / sizeof(int);
      leaveOpen(pipefd, NUM_PIPES, openList, openLen);
      dupIO(frameProcessorOutFrequency, STDOUT_FILENO);
      dupIO(pipefd[spectrogramOut][0], STDIN_FILENO);
      closefds(openList, openLen);
      execlp("python3", "python3", "../python/pitch_stdout.py", NULL);
      perror("execl(): cnn");
      exit(-1);
   } else if (child[cnn] < 0) {
      perror("fork");
      exit(-1);
   }
   return;
}

void envelopeProcess(pid_t child[], int pipefd[][2]) {
   child[envelope] = fork();
   if (child[envelope] == 0) {
      int openList[] = {pipefd[downsamplerOut2][0]};
      int openLen = sizeof(openList) / sizeof(int);
      leaveOpen(pipefd, NUM_PIPES, openList, openLen);
      dupIO(frameProcessorOutAmplitude, STDOUT_FILENO);
      dupIO(pipefd[downsamplerOut2][0], STDIN_FILENO);
      closefds(openList, openLen);
      execl("./envelopeCNN", "envelopeCNN", NULL);
      perror("execl(): envelope");
      exit(-1);
   } else if (child[envelope] < 0) {
      perror("fork");
      exit(-1);
   }
   return;
}