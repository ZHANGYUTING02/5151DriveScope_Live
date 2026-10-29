<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login } from '../stores/auth'
import AppIcon from '../components/AppIcon.vue'
const route = useRoute(), router = useRouter()
const username = ref('driver'), password = ref('12345'), error = ref(''), busy = ref(false), showPassword = ref(false)
const demos = [
 { id: 'driver', label: 'Driver', icon: 'car' },
 { id: 'enterprise', label: 'Enterprise', icon: 'grid' },
 { id: 'researcher', label: 'Researcher', icon: 'bolt' },
 { id: 'reviewer', label: 'Reviewer', icon: 'shield' },
 { id: 'admin', label: 'Admin', icon: 'settings' },
]
async function submit() {
 if (busy.value) return
 busy.value = true; error.value = ''
 try {
  const user = await login(username.value.trim(), password.value)
  const fallback = user.role === 'ADMIN' ? '/admin' : '/app'
  const redirect = route.query.redirect
  await router.push(typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//') ? redirect : fallback)
 } catch (e) { error.value = (e as Error).message }
 finally { busy.value = false }
}
function fill(id: string) { username.value = id; password.value = '12345'; error.value = '' }
</script>

<template>
 <main class="signin-page">
  <section class="signin-story" aria-label="DriveScope Live overview">
   <div class="signin-brand"><svg width="35" height="42" viewBox="0 0 34 40" fill="none" aria-hidden="true"><path d="M3 32 17 4l14 28M10 28l7-15 7 15M17 4v33" stroke="currentColor" stroke-width="2"/><path d="m13 34 4-9 4 9" fill="currentColor"/></svg><div>DriveScope <b>Live</b><small>SEE FURTHER. DRIVE SAFER.</small></div></div>
   <div class="story-content"><span class="story-kicker"><i></i> ROAD INTELLIGENCE, CONNECTED</span><h1>See every road segment,<br>connect every decision<span>.</span></h1><p class="story-description">From road perception to human review, images become evidence,<br>and every role works from the same facts.</p>
    <div class="road-visual" aria-label="Road perception workflow diagram">
     <div class="visual-top"><span><i></i> PERCEPTION WORKSPACE</span><span>Concept view</span></div>
     <svg class="road-art" viewBox="0 0 540 260" fill="none" aria-hidden="true">
      <defs><linearGradient id="roadFade" x1="270" y1="35" x2="270" y2="260" gradientUnits="userSpaceOnUse"><stop stop-color="#28659c" stop-opacity=".05"/><stop offset="1" stop-color="#418bd4" stop-opacity=".24"/></linearGradient><linearGradient id="pathFade" x1="270" y1="90" x2="270" y2="260" gradientUnits="userSpaceOnUse"><stop stop-color="#65bfff" stop-opacity=".08"/><stop offset="1" stop-color="#65bfff" stop-opacity=".8"/></linearGradient></defs>
      <path d="M230 35h80L495 260H45Z" fill="url(#roadFade)"/>
      <g stroke="#2b4766" stroke-width="1"><path d="M0 238h540M0 185h540M0 143h540M0 110h540M0 84h540M0 63h540M0 46h540M70 0 0 260M145 0 90 260M220 0l-15 260M320 0l15 260M395 0l55 260M470 0l70 260" opacity=".4"/></g>
      <path d="m230 35-185 225M310 35l185 225" stroke="#5683b2" stroke-width="1.5"/>
      <path d="m256 35-56 225M283 35l57 225" stroke="#81a9ce" stroke-width="2" stroke-dasharray="13 15" opacity=".5"/>
      <path d="M270 80v180" stroke="url(#pathFade)" stroke-width="3" stroke-dasharray="8 9"/>
      <path d="m259 220 11-15 11 15m-22 27 11-15 11 15" stroke="#68b8ff" stroke-width="2"/>
      <rect x="249" y="101" width="41" height="34" rx="6" fill="#2d5076" stroke="#719bcc"/><path d="m256 106-3 13h33l-4-13Z" fill="#152e4b"/><path d="M254 126h6m19 0h6" stroke="#abd4ff" stroke-width="3"/>
      <path d="M239 106V93h15m32 0h14v13m0 26v13h-14m-32 0h-15v-13" stroke="#5ea7ff" stroke-width="2"/>
      <rect x="313" y="159" width="54" height="43" rx="7" fill="#244663" stroke="#537b9d"/><path d="m323 165-5 16h44l-5-16Z" fill="#122b43"/>
      <path d="M305 159v-9h16m39 0h15v12m0 34v15h-15m-39 0h-16v-15" stroke="#52c9ae" stroke-width="2"/>
      <rect x="123" y="111" width="36" height="73" rx="3" stroke="#e9b75d" stroke-width="1.5"/><circle cx="141" cy="128" r="5" fill="#b3a380"/><path d="M141 136v20m0-15-9 9m9-9 9 8m-9 7-7 17m7-17 7 17" stroke="#b3a380" stroke-width="3" stroke-linecap="round"/>
      <g font-family="sans-serif" font-size="8" letter-spacing="1"><text x="239" y="84" fill="#85bdff">VEHICLE</text><text x="305" y="141" fill="#6dd5bf">VEHICLE</text><text x="123" y="103" fill="#edc27e">PEDESTRIAN</text></g>
     </svg>
     <div class="visual-bottom"><span><AppIcon name="image" :size="15" /> Capture</span><i></i><span><AppIcon name="bolt" :size="15" /> Perception analysis</span><i></i><span><AppIcon name="shield" :size="15" /> Evidence review</span></div>
    </div>
    <div class="story-features"><div><AppIcon name="users" :size="19" /><span>Multi-role collaboration<small>Separate roles, connected facts</small></span></div><div><AppIcon name="shield" :size="19" /><span>Traceable evidence<small>Every analysis keeps its basis</small></span></div></div>
   </div>
   <div class="story-footer"><span>SYSEN 5151 · TEAM 10</span><span>Perceive · Understand · Collaborate</span></div>
  </section>
  <section class="signin-workspace">
   <div class="signin-top"><span>Road vision perception platform</span><span class="prototype-badge">Local demo environment</span></div>
   <div class="signin-form-wrap"><div class="welcome-icon"><AppIcon name="car" :size="27" /></div><span class="welcome-kicker">WELCOME TO DRIVESCOPE</span><h2>Welcome back</h2><p class="signin-subtitle">Sign in to your workspace and continue exploring road vision.</p>
    <form class="signin-form" @submit.prevent="submit">
     <label for="signin-username">Account<span>ACCOUNT</span></label><div class="signin-input"><AppIcon name="users" :size="18" /><input id="signin-username" v-model="username" name="username" autocomplete="username" placeholder="Enter account" required :disabled="busy" :aria-invalid="!!error" /></div>
     <label for="signin-password">PASSWORD<span>PASSWORD</span></label><div class="signin-input"><AppIcon name="shield" :size="18" /><input id="signin-password" v-model="password" name="password" :type="showPassword ? 'text' : 'password'" autocomplete="current-password" placeholder="Enter password" required :disabled="busy" :aria-invalid="!!error" /><button class="password-toggle" type="button" :aria-label="showPassword ? 'Hide password' : 'Show password'" :aria-pressed="showPassword" @click="showPassword = !showPassword"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/><path v-if="!showPassword" d="m3 3 18 18"/></svg></button></div>
     <div v-if="error" class="signin-error" role="alert"><AppIcon name="alert" :size="17" />{{ error }}</div>
     <button class="signin-submit" type="submit" :disabled="busy"><span>{{ busy ? 'Signing in...' : 'Sign in' }}</span><AppIcon :name="busy ? 'clock' : 'arrow'" :size="18" /></button>
     <p class="signin-access"><AppIcon name="shield" :size="13" /> Your role determines the workspace you enter</p>
    </form>
    <div class="signin-demos"><div class="demo-divider"><span>Choose a role for a quick demo</span></div><div class="demo-role-grid"><button v-for="a in demos" :key="a.id" type="button" :class="{ selected: username === a.id }" :aria-pressed="username === a.id" :disabled="busy" @click="fill(a.id)"><AppIcon :name="a.icon" :size="19" /><span>{{ a.label }}</span></button></div><p>Choose a role to fill demo credentials, then sign in.</p></div>
   </div>
   <footer class="signin-footer"><span>© {{ new Date().getFullYear() }} DriveScope Live</span><span>Assistive analysis only · Not for vehicle control</span></footer>
  </section>
 </main>
</template>

<style scoped>
.signin-page{display:grid;grid-template-columns:minmax(0,1fr) minmax(480px,1fr);width:100%;min-height:100svh;margin:0;background:#f8faff;color:#173354;font-family:Manrope,"Noto Sans SC",sans-serif}.signin-story{background:radial-gradient(ellipse at 80% 40%,#1d4467 0%,transparent 65%),linear-gradient(150deg,#112a48,#0c2039 80%);color:white;display:flex;flex-direction:column;padding:38px clamp(32px,5vw,84px) 26px;position:relative;overflow:hidden}.signin-brand{display:flex;align-items:center;gap:10px;font-size:20px;font-weight:800;letter-spacing:-.3px}.signin-brand>svg{color:#69adff;flex-shrink:0}.signin-brand b{color:#599dff}.signin-brand small{display:block;font-size:8px;letter-spacing:1.7px;font-weight:400;color:#90a9c3;margin-top:5px}.story-content{margin:auto 0;padding:55px 0 40px;max-width:560px}.story-kicker{display:flex;align-items:center;gap:9px;font-size:9px;letter-spacing:2px;color:#9cb9d7}.story-kicker i{width:5px;height:5px;border-radius:50%;background:#74b3ff;box-shadow:0 0 12px #75b4ff88}.story-content h1{font-size:clamp(30px,3.2vw,48px);line-height:1.45;letter-spacing:-1px;font-weight:700;margin:22px 0 15px}.story-content h1>span{color:#71b6ff}.story-description{font-size:12px;line-height:2;color:#9eb3cd;margin:0 0 28px}.road-visual{border:1px solid #52759c40;border-radius:13px;background:linear-gradient(140deg,#25496b50,#0b203738);overflow:hidden;box-shadow:0 15px 50px #03132615}.visual-top{display:flex;justify-content:space-between;padding:16px 17px;color:#829fbe;font-size:8px;letter-spacing:1px}.visual-top span:first-child{display:flex;align-items:center;gap:7px}.visual-top i{width:5px;height:5px;background:#62c5b1;border-radius:50%}.visual-top span:last-child{font-size:9px;letter-spacing:0;color:#748da9}.road-art{display:block;width:100%;max-height:245px}.visual-bottom{display:flex;align-items:center;justify-content:space-between;padding:15px 18px;background:#0f233950;border-top:1px solid #53719325}.visual-bottom span{display:flex;align-items:center;gap:6px;font-size:9px;white-space:nowrap;color:#a9bfd8}.visual-bottom svg{color:#6e9ac9}.visual-bottom>i{height:1px;width:18px;background:#426488}.story-features{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:26px}.story-features>div{display:flex;align-items:center;gap:10px;color:#83abda}.story-features span{font-size:11px;color:#c9d7e8}.story-features small{display:block;font-size:9px;color:#7f99b7;margin-top:5px}.story-footer{display:flex;justify-content:space-between;gap:15px;font-size:8px;color:#6e89a7;letter-spacing:1.2px}.signin-workspace{display:flex;flex-direction:column;padding:38px clamp(28px,4vw,64px) 26px;background:radial-gradient(ellipse at 100% 0%,#eaf1ff70,transparent 50%),#f9fbff}.signin-top{display:flex;justify-content:space-between;align-items:center;font-size:10px;color:#8a9cb3;gap:15px}.prototype-badge{border:1px solid #dde7f4;border-radius:20px;padding:6px 10px;color:#728dab;font-size:9px;background:#f2f6fd}.signin-form-wrap{width:100%;max-width:390px;margin:auto; padding:48px 0}.welcome-icon{width:49px;height:49px;display:grid;place-items:center;color:#3d80ef;background:#eaf2ff;border:1px solid #dce9fe;border-radius:13px;margin-bottom:23px}.welcome-kicker{font-size:9px;letter-spacing:1.8px;color:#7194c3;font-weight:600}.signin-form-wrap h2{font-size:32px;letter-spacing:-1px;margin:10px 0 9px;color:#18365b}.signin-subtitle{font-size:12px;color:#8b9bb1;margin:0 0 31px}.signin-form>label{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:600;margin:20px 0 9px;color:#354f70}.signin-form>label>span{font-size:8px;letter-spacing:1px;font-weight:400;color:#9aaac0}.signin-input{display:flex;align-items:center;gap:12px;padding:0 14px;border:1px solid #dce5f0;border-radius:8px;background:white;color:#9aaec7;transition:border-color .2s,box-shadow .2s}.signin-input:focus-within{border-color:#6397ef;box-shadow:0 0 0 3px #4387ff0d}.signin-input input{padding:14px 0;min-width:0;flex:1;background:transparent;border:0;outline:none;color:#294565;font-size:13px;border-radius:0;height:48px}.signin-input input::placeholder{color:#adb9c9}.signin-input>svg{flex-shrink:0}.signin-input .password-toggle{display:flex;align-items:center;justify-content:center;border:0;background:none;color:#93a5bd;padding:8px;flex-shrink:0}.signin-submit{width:100%;margin-top:25px;padding:14px 18px;display:flex;align-items:center;justify-content:center;gap:14px;border:0!important;border-radius:8px!important;background:linear-gradient(100deg,#2a75f7,#2162e5);box-shadow:0 7px 16px #2266e720;color:white;font-size:13px;font-weight:600;min-height:48px}.signin-submit:hover{background:#1c5cd6}.signin-submit:disabled{opacity:.6}.signin-access{font-size:9px;color:#9aaac0;display:flex;align-items:center;justify-content:center;gap:5px;margin:13px 0 0}.signin-error{display:flex;align-items:center;gap:8px;font-size:11px;color:#be4257;background:#fff0f2;border:1px solid #f1d7de;border-radius:7px;margin-top:15px;padding:11px;line-height:1.6}.signin-error svg{flex-shrink:0}.signin-demos{margin-top:32px}.demo-divider{display:flex;align-items:center;gap:14px;color:#9aacc1;font-size:9px}.demo-divider:before,.demo-divider:after{content:"";height:1px;background:#e3ebf5;flex:1}.demo-role-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-top:19px}.demo-role-grid button{display:flex;flex-direction:column;align-items:center;gap:9px;border:1px solid #e1e9f3;background:#fff;color:#8196b1;padding:13px 2px;border-radius:8px;font-size:9px;white-space:nowrap;transition:background .2s,border-color .2s}.demo-role-grid button.selected{background:#edf4ff;border-color:#91b6f5;color:#3679e5}.demo-role-grid button:hover{border-color:#91b6f5;color:#3679e5}.signin-demos>p{font-size:9px;text-align:center;color:#a1afc1;line-height:1.7;margin-top:12px}.signin-footer{display:flex;justify-content:space-between;gap:14px;font-size:8px;color:#9baac0}.signin-page button:focus-visible{outline:3px solid #8ab7ff;outline-offset:3px}
@media(min-width:1600px){.signin-form-wrap{max-width:420px}.story-content{padding:65px 0}.road-art{max-height:280px}}
@media(max-width:1050px){.signin-page{grid-template-columns:minmax(0,1fr) minmax(420px,1fr)}.signin-story{padding:30px}.signin-workspace{padding:30px}.story-content h1{font-size:32px}.story-content{padding:45px 0}.visual-bottom{padding:13px 10px}.visual-bottom>i{width:10px}.story-features{gap:10px}.story-features small{font-size:8px}.signin-footer{flex-direction:column;gap:5px}}
@media(max-width:760px){.signin-page{grid-template-columns:1fr}.signin-story{padding:22px 25px}.signin-brand{font-size:17px}.signin-brand svg{width:28px;height:34px}.story-content{padding:26px 0 6px;max-width:none}.story-content h1{font-size:27px;margin:12px 0 8px}.story-content h1 br{display:none}.story-description{font-size:10px;margin:0;line-height:1.8}.story-description br{display:none}.story-kicker{font-size:7px;letter-spacing:1.5px}.road-visual,.story-features,.story-footer{display:none}.signin-workspace{padding:24px;min-height:calc(100svh - 230px)}.signin-top{font-size:9px}.signin-form-wrap{max-width:400px;padding:28px 0 35px}.welcome-icon{display:none}.signin-form-wrap h2{font-size:27px}.signin-subtitle{font-size:11px;margin-bottom:23px}.signin-demos{margin-top:27px}.signin-footer{flex-direction:row;font-size:7px}.demo-role-grid{gap:6px}.demo-role-grid button{font-size:8px}.signin-access{font-size:8px}}
@media(prefers-reduced-motion:reduce){.signin-page *{transition:none!important}}
</style>
