export type Sealed={version:1,salt:string,iv:string,data:string}
const b64=(buffer:ArrayBuffer|Uint8Array)=>btoa(String.fromCharCode(...new Uint8Array(buffer instanceof Uint8Array?buffer.buffer:buffer)))
const bytes=(s:string)=>Uint8Array.from(atob(s),x=>x.charCodeAt(0))
export async function derive(password:string,salt:Uint8Array<ArrayBuffer>){
 const material=await crypto.subtle.importKey('raw',new TextEncoder().encode(password),'PBKDF2',false,['deriveKey'])
 return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:310000,hash:'SHA-256'},material,{name:'AES-GCM',length:256},false,['encrypt','decrypt'])
}
export async function seal(text:string,key:CryptoKey,salt:Uint8Array<ArrayBuffer>):Promise<Sealed>{
 const iv=crypto.getRandomValues(new Uint8Array(12))
 const data=await crypto.subtle.encrypt({name:'AES-GCM',iv},key,new TextEncoder().encode(text))
 return {version:1,salt:b64(salt),iv:b64(iv),data:b64(data)}
}
export async function unlock(password:string,record:Sealed){
 if(record.version!==1)throw Error('Formato note non supportato')
 const salt=bytes(record.salt),key=await derive(password,salt)
 const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes(record.iv)},key,bytes(record.data))
 return {text:new TextDecoder().decode(plain),key,salt}
}
