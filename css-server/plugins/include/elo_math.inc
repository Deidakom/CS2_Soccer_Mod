// Rating rules of the CS2 mod (EloMath.cs): start 1500, K 32, points against the own team average move up to K/2.
#define ELO_START 1500.0
#define ELO_K 32.0
stock float Elo_Expected(float own, float other) { return 1.0 / (1.0 + Pow(10.0, (other - own) / 400.0)); }
stock float Elo_Delta(float own, float other, bool won, float points, float average)
{
	float ratio = (points - average) / (average > 1.0 ? average : 1.0);
	if (ratio > 1.0) ratio = 1.0; else if (ratio < -1.0) ratio = -1.0;
	return ELO_K * ((won ? 1.0 : 0.0) - Elo_Expected(own, other)) + ratio * ELO_K * 0.5;
}
stock bool Elo_Rated(int a, int b) { return a == b && (a == 5 || a == 6); }
stock float Elo_Gap(float a, float b) { float m = (a + b) / 2.0; return m > 0.0 ? FloatAbs(a - b) / m * 100.0 : 0.0; }
stock int Elo_Attribute(int below, int total) { return total < 1 ? 99 : 40 + RoundToNearest(float(below) / float(total) * 59.0); }
