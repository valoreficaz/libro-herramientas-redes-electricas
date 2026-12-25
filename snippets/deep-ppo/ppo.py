# Herramientas para redes eléctricas, código del libro: Esquema mínimo de PPO
import torch

def ppo_update(policy, optimizer, batch, clip=0.2, epochs=10):
    obs, acts, logp_old, returns, adv = batch
    for _ in range(epochs):
        dist  = policy.distribution(obs)
        logp  = dist.log_prob(acts).sum(-1)
        ratio = (logp - logp_old).exp()
        surr1 = ratio * adv
        surr2 = torch.clamp(ratio, 1 - clip, 1 + clip) * adv
        loss_pi = -torch.min(surr1, surr2).mean()
        optimizer.zero_grad()
        loss_pi.backward()
        torch.nn.utils.clip_grad_norm_(policy.parameters(), 0.5)
        optimizer.step()
