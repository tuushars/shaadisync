const first=["Aarav","Vivaan","Aditya","Arjun","Ishaan","Kabir","Rohan","Dev","Anaya","Diya","Meera","Saanvi","Kavya","Ira","Myra","Nisha","Riya","Priya","Neha","Raghav","Suresh","Sunita","Manoj","Rekha","Amit","Pooja","Vikram","Asha","Anil","Radha","Karan","Kritika","Nikhil","Ishita","Rahul","Sonal","Rajesh","Geeta","Mohan","Vandana"];
const last=["Sharma","Khatri","Mehta","Gupta","Joshi","Agarwal","Kapoor","Patel","Rathore","Bansal","Singh","Verma","Malhotra","Jain","Choudhary","Saxena","Soni","Mathur","Bhatia","Rao"];
export function demo(count=80){
  const guests=Array.from({length:count},(_,i)=>({id:"g"+(i+1),name:first[i%first.length]+" "+last[Math.floor(i/4)%last.length],family:last[Math.floor(i/4)%last.length]+(i>=80?" "+(Math.floor(i/80)+1):""),senior:i%11===0,wheelchair:i%29===0,side:i<count/2?"Bride":"Groom"}));
  const tables=Array.from({length:Math.ceil(count/8)+2},(_,i)=>({id:"T"+(i+1),name:"Table "+String(i+1).padStart(2,"0"),capacity:8,warm:i<Math.ceil(count/24),accessible:i%4===0||i%4===1}));
  return {guests,tables,separations:[["g3","g41"],["g17","g18"]],assignments:{},metrics:null};
}
