# Smart Battery Health Optimizer - pure stdlib demo
from dataclasses import dataclass
@dataclass
class BatteryProfile:
    device:str; design_mah:int; current_mah:int; cycles:int
    avg_temp_c:float; charge_to_100_pct:int; deep_discharge_pct:int
    fast_charge_pct:int; age_months:int
    def capacity_pct(self): return self.current_mah/self.design_mah*100
    def cycle_wear(self): return min(self.cycles/1000*20,25)
    def heat_wear(self): return max(0,(self.avg_temp_c-30))*0.8
    def habit_wear(self):
        return self.charge_to_100_pct*0.04+self.deep_discharge_pct*0.06+self.fast_charge_pct*0.03
    def health_score(self):
        return max(0,min(100,self.capacity_pct()-self.heat_wear()-self.habit_wear()))
    def grade(self):
        s=self.health_score()
        return "Excellent" if s>=90 else "Good" if s>=80 else "Fair" if s>=70 else "Replace soon"
    def monthly_degradation_pct(self):
        base=0.25+max(0,self.avg_temp_c-32)*0.05
        return base+self.charge_to_100_pct*0.002+self.deep_discharge_pct*0.003
    def projected_capacity(self,months):
        return max(0,self.capacity_pct()-self.monthly_degradation_pct()*months)
    def months_to_80(self):
        if self.capacity_pct()<=80: return 0
        return (self.capacity_pct()-80)/self.monthly_degradation_pct()
    def recommendations(self):
        recs=[]
        if self.charge_to_100_pct>60:
            recs.append(("Limit charge to 80-85% for daily use",self.charge_to_100_pct*0.02))
        if self.deep_discharge_pct>30:
            recs.append(("Recharge before dropping below 20%",self.deep_discharge_pct*0.03))
        if self.avg_temp_c>35:
            recs.append(("Avoid charging in heat / remove case while charging",self.heat_wear()*0.5))
        if self.fast_charge_pct>70:
            recs.append(("Use normal charging overnight, fast charge only when needed",1.2))
        if self.cycles>700: recs.append(("Plan a battery replacement budget",0))
        if not recs: recs.append(("Habits look healthy - keep the 20-85% range",0))
        return sorted(recs,key=lambda r:r[1],reverse=True)
def analyse(profiles):
    print("=== Smart Battery Health Report ===")
    ranked=sorted(profiles,key=lambda p:p.health_score(),reverse=True)
    for p in ranked:
        print(f"\n{p.device} ({p.age_months} months, {p.cycles} cycles)")
        print(f" Capacity: {p.current_mah}/{p.design_mah} mAh = {p.capacity_pct():.1f}%")
        print(f" Health score: {p.health_score():.1f}/100 ({p.grade()})")
        print(f" Wear -> heat {p.heat_wear():.1f}, habits {p.habit_wear():.1f}, cycle index {p.cycle_wear():.1f}")
        print(f" Projected capacity: 6mo {p.projected_capacity(6):.1f}% | 12mo {p.projected_capacity(12):.1f}%")
        print(f" Months until 80% capacity: {p.months_to_80():.0f}")
        print(" Recommendations:")
        for text,impact in p.recommendations():
            suffix=f" (saves ~{impact:.1f}%/yr)" if impact else ""
            print(f"  - {text}{suffix}")
    avg=sum(p.health_score() for p in profiles)/len(profiles)
    print(f"\nFleet average health: {avg:.1f}/100 across {len(profiles)} devices")
    print(f"Needs attention first: {ranked[-1].device} ({ranked[-1].grade()})")
    return ranked
def demo_profiles():
    return [BatteryProfile("Shabd Phone",5000,4620,410,34.5,80,25,60,14),
        BatteryProfile("MacBook Air",4380,4010,520,31.0,55,10,20,22),
        BatteryProfile("Old Android",4000,2980,890,38.0,95,60,85,38),
        BatteryProfile("Tablet",8000,7640,180,29.5,40,8,10,10)]
def main():
    profiles=demo_profiles(); ranked=analyse(profiles); charging_window_plan(profiles)
    assert ranked[0].health_score()>=ranked[-1].health_score()
    assert all(0<=p.health_score()<=100 for p in ranked)
def charging_window_plan(profiles):
    # Lithium batteries age fastest at the extremes of charge.
    # Daily use inside a 20-85% window trades a little runtime
    # for a noticeably longer overall lifespan.
    print("\nSuggested charging windows (20-85% rule):")
    for p in profiles:
        usable=(0.85-0.20)*p.current_mah
        print(f" - {p.device}: use ~{usable:.0f} mAh per charge cycle, "
              f"top up before {0.20*p.current_mah:.0f} mAh remaining")
    print(" Keeping charge between 20% and 85% roughly halves")
    print(" calendar ageing compared with sitting at 100% all day.")
    healthiest=max(profiles,key=lambda p:p.health_score())
    print(f" Healthiest device to copy habits from: {healthiest.device}")
if __name__=="__main__":
    main()
