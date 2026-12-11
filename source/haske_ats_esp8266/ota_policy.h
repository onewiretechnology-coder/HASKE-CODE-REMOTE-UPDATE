#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

// Shared, host-tested OTA policy. Keep both controller copies identical.
inline bool otaVersion(const char* text, uint32_t& version) {
  if (!text) return false;
  uint32_t parts[3] = {0, 0, 0};
  for (int i = 0; i < 3; ++i) {
    int digits = 0;
    while (*text >= '0' && *text <= '9') {
      parts[i] = parts[i] * 10 + (*text++ - '0');
      if (++digits > 3 || parts[i] > 999) return false;
    }
    if (!digits) return false;
    if (i < 2 && *text++ != '.') return false;
  }
  if (*text) return false;
  version = parts[0] * 1000000UL + parts[1] * 1000UL + parts[2];
  return true;
}

inline bool otaAllowed(const char* board, const char* expectedBoard,
                       const char* version, const char* currentVersion,
                       const char* md5, uint32_t size) {
  uint32_t candidate = 0, current = 0;
  if (!board || strcmp(board, expectedBoard) != 0 ||
      !otaVersion(version, candidate) || !otaVersion(currentVersion, current) ||
      candidate <= current || size < 32 || size > 4UL * 1024UL * 1024UL ||
      !md5 || strlen(md5) != 32) return false;
  for (size_t i = 0; i < 32; ++i)
    if (!((md5[i] >= '0' && md5[i] <= '9') || (md5[i] >= 'a' && md5[i] <= 'f'))) return false;
  return true;
}