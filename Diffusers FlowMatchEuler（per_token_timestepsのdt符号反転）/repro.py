"""Minimal repro for diffusers FlowMatchEuler per_token_timesteps dt sign inversion (487cf638)."""
sigmas = [1.0, 0.750249981880188, 0.5005000233650208, 0.25075000524520874, 0.0010000000474974513, 0.0]
current_sigma = sigmas[2]
next_sigma = sigmas[3]
sample = 0.0
model_output = 1.0

# Mirrors scheduling_flow_match_euler_discrete.py:505 vs :513, :520
dt_per_token = current_sigma - next_sigma
dt_standard = next_sigma - current_sigma
prev_per_token = sample + dt_per_token * model_output
prev_standard = sample + dt_standard * model_output

print(f"current_sigma={current_sigma:.9f} next_sigma={next_sigma:.9f}")
print(f"standard dt={dt_standard:+.9f} -> prev_sample={prev_standard:+.9f}")
print(f"per_token dt={dt_per_token:+.9f} -> prev_sample={prev_per_token:+.9f}")
assert dt_per_token == -dt_standard and prev_per_token == -prev_standard
