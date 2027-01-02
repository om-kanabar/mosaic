<!-- Copyright (c) 2026-2027 Om Kanabar
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License. -->


This is the tiebreaker protocol in deciding which bandwidth and sample multiplier is best

$x_g = \text{accuracy with mosaic}_g - \text{ accuracy without mosaic}_g$

1. Mean difference where higher is better

$\frac{\sum_{g = 1}^{\text{\# of trials}}x_g}{\text{\# of trials}}$

2. Stability Score where higher is better

$\text{Mean difference} - \sigma$

3. Median where higher is better

$x_\frac{x+1}{2}$

4. Mode where higher is better. If there is none then move on to 5

5. Interquartile Range where lower is better

$x_{\left\lceil \frac{3n}{4}\right\rceil }-x_{\left\lceil \frac{n}{4}\right\rceil }$

6. Range where lower is better

$\max(x) - \min(x)$

7. Quartile 1 where higher is better

$x_{\frac{n}{4}}$

8. Quartile 3 where higher is better

$x_{\frac{3n}{4}}$

9. Standard Deviation where lower is better

$\sqrt{\frac{\sum (x_i - \mu)^2}{n}}$

10. The seed corresponding to the highest-performing trial where higher is better (TIEBREAKER)

11. Psuedorandomly generated number where higher is better where there can be no conflicts of numbers (TIEBREAKER)