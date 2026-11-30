#ifndef OPENJ7_TYPES_H
#define OPENJ7_TYPES_H

#if defined(__C51__)
typedef unsigned char uint8_t;
typedef unsigned int uint16_t;
typedef unsigned long uint32_t;
typedef signed long int32_t;
#define OPENJ7_INT6_BANKED_DECL
#define OPENJ7_INT6_BANKED_DEF using 3
#define OPENJ7_XDATA xdata
#define OPENJ7_XDATA_CONST_POINTER(type) const type xdata *
#define OPENJ7_XDATA_POINTER(type) type xdata *

#ifndef INT32_MAX
#define INT32_MAX 2147483647L
#endif
#ifndef INT32_MIN
#define INT32_MIN (-2147483647L - 1L)
#endif
#else
#include <stdint.h>
#if defined(__SDCC_mcs51)
#define OPENJ7_INT6_BANKED_DECL __using(3)
#define OPENJ7_INT6_BANKED_DEF __using(3)
#define OPENJ7_XDATA __xdata
#define OPENJ7_XDATA_CONST_POINTER(type) __xdata const type *
#define OPENJ7_XDATA_POINTER(type) __xdata type *
#else
#define OPENJ7_INT6_BANKED_DECL
#define OPENJ7_INT6_BANKED_DEF
#define OPENJ7_XDATA
#define OPENJ7_XDATA_CONST_POINTER(type) const type *
#define OPENJ7_XDATA_POINTER(type) type *
#endif
#endif

#endif
