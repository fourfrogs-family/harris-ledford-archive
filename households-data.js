/* One household on the Wheel (Council review, Halley 19 Dec 2026): households the Research Desk has verified from the
   census page itself (C8, /mnt/project-files/research-desk/verification-households-wheel-19dec.md). Only verified
   households, and only public people who are not living, may be listed. Others in the household who are not Wheel
   people are left out. wheel-patterns.js reads this; tools/wheel_patterns_19dec.py loads it. */
window.FF_HOUSEHOLDS = [
  { label: '1920 census, Cincinnati', verified: true, pids: ['P008', 'P009', 'P004', 'P017'],
    source: '1920 US census, Cincinnati ward 26, Hamilton Co., Ohio, ED 446, sheet 2B, dwelling 27, family 33, lines 68–75 (NARA T625 roll 1395)' }
];
