use std::env;
fn main() {
    let seed=env::args().nth(1).expect("seed").parse::<u32>().expect("integer seed");
    let cx=108.0+f64::from(seed%5);
    for j in 0..5 {
        let rad=23.0+7.0*f64::from(j);
        let colors=["#f1bf8c","#d9a48b","#b68391","#91799a","#727d9b"];
        print!("{} {:.2} {:.3} {:.3}",colors[j],2.0-f64::from(j as u32)*0.24,0.13+0.04*f64::from(j as u32),0.64+0.045*f64::from(j as u32));
        for i in 0..=26 {
            let a = 3.33 + 2.72 * (i as f64)/26.0;
            let x=cx+rad*a.cos(); let y=137.0+1.12*rad*a.sin();
            print!(" {:.3} {:.3}",x,y);
        }
        println!();
    }
    for j in 0..5 {
        let x=cx+(j as f64-2.0)*9.0;
        println!("#cba6a5 1.20 0.39 0.66 {:.3} {:.3}",x,152.0+((j as f64)-2.0).abs()*3.0);
    }
}
